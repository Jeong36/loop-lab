"""결정-테스트-루프-리뷰 그래프. 전체 설명은 README.md.

  시작 전: 직전 review.json에 미판정 원인이 있으면 실행 거부

  decisions.md 있음 → [write_tests] → [check_red] ──실패 확인──> [implement]
  decisions.md 없음 ─────────────────────────────────────────> [implement]
                                       └──이미 통과──> NO_RED

  [implement] ──통과──> [review] ──high 없음──> DONE (low는 review.json에 기록만)
       │                    └────high 있음──> HUMAN (review.json을 사람이 검토)
       └──실패──> STUCK

노드는 함수, 엣지는 각 함수가 돌려주는 다음 노드 이름이다.
"""
import functools
import json
import os
import re
import subprocess
import sys
from pathlib import Path

print = functools.partial(print, flush=True)
ROOT = Path(__file__).resolve().parent

REVIEW_PROMPT = """너는 코드 리뷰어다. 코드를 수정하지 말고 읽기만 한다.
src/strutil.py와 tests/test_strutil.py를 읽어라.
모든 테스트는 이미 통과한다. 네 일은 테스트가 확인하지 않는 빈틈을 찾는 것이다.
빈틈을 찾으면 원인별로 묶어라. 원인이 같으면 함수나 입력이 달라도 한 항목이다.
각 항목의 심각도는 아래 리뷰 기준을 따라 매겨라. 확실한 것만 보고한다.
현재 출력은 코드를 읽고 추론한 값이다. 빈틈이 없으면 issues를 빈 배열로 둔다."""


def known_causes():
    """judgments.jsonl에서 원인별 가장 최근 판정을 모은다."""
    log = ROOT / "judgments.jsonl"
    known = {}
    if log.exists():
        for line in log.read_text().splitlines():
            if line:
                e = json.loads(line)
                known[e["issue"]["cause_id"]] = e
    return known


def review_prompt(include_known=True):
    policy = re.sub(r"<!--.*?-->\n*", "", (ROOT / "REVIEW_POLICY.md").read_text(), flags=re.S)
    prompt = REVIEW_PROMPT + "\n\n" + policy
    known = known_causes() if include_known else {}
    if known:
        rows = "\n".join(f"- {cid} (사람 판정: {e['human_severity']}): {e['issue']['root_cause']}"
                         for cid, e in known.items())
        prompt += ("\n\n# 이미 사람이 판정한 원인\n\n"
                   "같은 원인을 다시 찾으면 아래 cause_id를 그대로 쓰고, 심각도는 사람 판정을 따른다.\n"
                   "새 원인이면 영어 소문자와 하이픈으로 짧은 cause_id를 새로 짓는다.\n\n" + rows + "\n")
    return prompt

REVIEW_SCHEMA = {
    "type": "object",
    "properties": {
        "issues": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "cause_id": {"type": "string"},
                    "root_cause": {"type": "string"},
                    "severity": {"type": "string", "enum": ["high", "low"]},
                    "functions": {"type": "array", "items": {"type": "string"}},
                    "examples": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "input": {"type": "string"},
                                "current_output": {"type": "string"},
                                "expected_output": {"type": "string"},
                            },
                            "required": ["input", "current_output", "expected_output"],
                        },
                    },
                    "severity_reason": {"type": "string"},
                },
                "required": ["cause_id", "root_cause", "severity", "functions", "examples", "severity_reason"],
            },
        }
    },
    "required": ["issues"],
}


def git_dirty():
    out = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True)
    return out.stdout.strip()


WRITE_TESTS_PROMPT = """너는 테스트 작성자다. decisions.md에 사람이 내린 결정이 있다.
각 결정을 tests/test_strutil.py의 테스트로 옮겨라.
- tests/ 만 수정한다. src/ 는 절대 수정하지 않는다.
- 기존 테스트는 지우거나 바꾸지 않고, 새 테스트 메서드를 추가만 한다.
- 결정 하나당 최소 한 개, 결정의 경계 사례까지 확인하는 테스트를 쓴다.
- 새 테스트는 지금 코드에서 실패해야 정상이다. 통과시키려고 하지 마라."""


def write_tests():
    print("● [write_tests] decisions.md → 테스트 작성 (tests/만 수정 가능)")
    subprocess.run(
        ["claude", "-p", WRITE_TESTS_PROMPT,
         "--permission-mode", "acceptEdits",
         "--allowedTools", "Read,Edit,Bash(python3 -m unittest:*)",
         "--max-budget-usd", "2"],
        cwd=ROOT, capture_output=True, text=True,
    )
    changed = subprocess.run(["git", "status", "--porcelain", "--", "src"], cwd=ROOT,
                             capture_output=True, text=True).stdout.strip()
    if changed:
        subprocess.run(["git", "checkout", "-q", "--", "src"], cwd=ROOT)
        sys.exit("🚫 테스트 작성자가 src/를 바꿈 → 되돌리고 중단")
    subprocess.run(["git", "--no-pager", "diff", "--stat", "--", "tests"], cwd=ROOT)
    return "check_red"


def check_red():
    print("● [check_red] 새 테스트가 지금 코드에서 실패하는지 확인")
    out = subprocess.run(["python3", "-m", "unittest", "discover", "-s", "tests", "-t", "."],
                         cwd=ROOT, capture_output=True, text=True)
    if out.returncode == 0:
        return "NO_RED"
    for line in out.stderr.splitlines():
        if line.startswith(("FAIL:", "ERROR:")):
            print("   " + line)
    subprocess.run(["git", "rm", "-q", "decisions.md"], cwd=ROOT)
    subprocess.run(["git", "add", "tests"], cwd=ROOT)
    subprocess.run(["git", "commit", "-qm", "test: decisions.md 반영 (write_tests 노드)"], cwd=ROOT)
    print("   테스트 커밋, decisions.md 소비")
    return "implement"


def implement():
    print("● [implement] loop.sh 실행")
    rc = subprocess.run(["./loop.sh"], cwd=ROOT, env={**os.environ, "MAX": "5"}).returncode
    return "review" if rc == 0 else "STUCK"


def review():
    print("● [review] 리뷰 에이전트 실행 (읽기 전용)")
    before = git_dirty()
    proc = subprocess.run(
        ["claude", "-p", review_prompt(),
         "--output-format", "json",
         "--json-schema", json.dumps(REVIEW_SCHEMA),
         "--allowedTools", "Read,Grep,Glob",
         "--max-budget-usd", "2"],
        cwd=ROOT, capture_output=True, text=True,
    )
    if git_dirty() != before:
        subprocess.run(["git", "checkout", "-q", "--", "src", "tests"], cwd=ROOT)
        sys.exit("🚫 리뷰어가 파일을 바꿈 → 되돌리고 중단")

    data = json.loads(proc.stdout)
    if data.get("is_error") or data.get("structured_output") is None:
        sys.exit(f"🚫 리뷰 실패: {data.get('subtype')} {data.get('errors')}")

    issues = data["structured_output"]["issues"]
    (ROOT / "review.json").write_text(json.dumps(issues, ensure_ascii=False, indent=2) + "\n")
    high = [i for i in issues if i["severity"] == "high"]
    print(f"   원인 {len(issues)}개 (high {len(high)}, low {len(issues) - len(high)}) · "
          f"비용 ${data['total_cost_usd']:.2f} · review.json에 저장")
    for i in issues:
        print(f"   - [{i['severity']}] {i['cause_id']}: {i['root_cause'][:60]}...")
    return "HUMAN" if high else "DONE"


NODES = {"write_tests": write_tests, "check_red": check_red,
         "implement": implement, "review": review}
TERMINAL = {
    "DONE": "✅ 테스트 통과, high 빈틈 없음 (low는 review.json에 기록). 판정 기록은 python3 judge.py",
    "HUMAN": "✋ 리뷰어가 high 빈틈을 찾음. review.json을 보고 어떤 테스트를 추가할지 사람이 정할 차례. 판정 기록은 python3 judge.py",
    "NO_RED": "⚠️ 새 테스트가 지금 코드에서 이미 통과함. 결정이 테스트에 담겼는지 사람이 확인할 차례",
    "STUCK": "⚠️ 루프가 테스트를 통과시키지 못함. 사람이 확인할 차례",
}

def unjudged():
    """직전 리뷰에서 사람이 아직 판정하지 않은 원인들."""
    review = ROOT / "review.json"
    if not review.exists():
        return []
    judged = known_causes()
    return [i for i in json.loads(review.read_text()) if i["cause_id"] not in judged]


if __name__ == "__main__":
    pending = unjudged()
    if pending:
        print("✋ 직전 리뷰에 판정하지 않은 원인이 있어 실행하지 않는다. 다음 리뷰가 review.json을 덮어쓰기 때문이다.")
        for i in pending:
            print(f"   - [{i['severity']}] {i['cause_id']}")
        sys.exit("   python3 judge.py 로 판정한 뒤 다시 실행한다")
    state = "write_tests" if (ROOT / "decisions.md").exists() else "implement"
    while state not in TERMINAL:
        state = NODES[state]()
    print(TERMINAL[state])
