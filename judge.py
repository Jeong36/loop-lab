"""review.json의 리뷰어 판정에 사람이 동의하는지 judgments.jsonl에 기록한다.

  python3 judge.py                              판정할 항목 목록 보기
  python3 judge.py 2 agree "메모"               2번 항목의 심각도에 동의
  python3 judge.py 1 disagree high "메모"       1번 항목은 high여야 한다고 기록

judgments.jsonl은 한 줄에 판정 하나씩 쌓이는 기록이고, 나중에 eval의 정답이 된다.
review.json은 다음 리뷰 때 덮어써지므로 판정할 항목을 통째로 함께 저장한다.
"""
import datetime
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REVIEW = ROOT / "review.json"
LOG = ROOT / "judgments.jsonl"
SEVERITIES = ("high", "low")


def judged_causes():
    if not LOG.exists():
        return set()
    return {json.loads(line)["issue"]["cause_id"] for line in LOG.read_text().splitlines() if line}


def show(issues):
    done = judged_causes()
    for n, issue in enumerate(issues, 1):
        mark = "판정함" if issue["cause_id"] in done else "미판정"
        print(f"[{n}] {issue['severity']:<4} ({mark}) {issue['cause_id']} · {', '.join(issue['functions'])}")
        print(f"    원인: {issue['root_cause']}")
        print(f"    리뷰어 근거: {issue['severity_reason']}")
        ex = issue["examples"][0]
        print(f"    예: {ex['input']} -> {ex['current_output']}\n")


def record(issues, args):
    n, verdict, rest = int(args[0]), args[1], args[2:]
    if not 1 <= n <= len(issues):
        sys.exit(f"항목 번호는 1~{len(issues)} 사이여야 한다")
    issue = issues[n - 1]
    if verdict == "agree":
        human_severity = issue["severity"]
    elif verdict == "disagree" and rest and rest[0] in SEVERITIES and rest[0] != issue["severity"]:
        human_severity, rest = rest[0], rest[1:]
    else:
        sys.exit("사용법: judge.py N agree [메모] | judge.py N disagree high|low [메모]\n"
                 "disagree에는 리뷰어와 다른 심각도를 함께 적는다")

    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
                            capture_output=True, text=True).stdout.strip()
    entry = {
        "at": datetime.datetime.now().isoformat(timespec="seconds"),
        "commit": commit,
        "verdict": verdict,
        "reviewer_severity": issue["severity"],
        "human_severity": human_severity,
        "note": " ".join(rest),
        "issue": issue,
    }
    with LOG.open("a") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(f"기록함: [{n}] 리뷰어 {issue['severity']} / 사람 {human_severity} ({verdict})")


if __name__ == "__main__":
    if not REVIEW.exists():
        sys.exit("review.json이 없다. graph.py를 먼저 실행한다")
    issues = json.loads(REVIEW.read_text())
    if len(sys.argv) == 1:
        show(issues)
    else:
        record(issues, sys.argv[1:])
