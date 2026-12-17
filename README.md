# loop-lab

AI 에이전트 작업 방식 중 **루프**와 **그래프**를 직접 돌려 보며 익히려고 만든 실습 저장소다.
작은 문자열 유틸 라이브러리(`src/strutil.py`)를 사람이 직접 짜지 않는다. 사람은 정답과 기준만 정하고, 헤드리스 Claude(`claude -p`)가 구현, 테스트 작성, 리뷰를 맡는다.

- **루프** (`loop.sh`): 테스트가 모두 통과할 때까지 `claude -p`를 한 번에 한 걸음씩 반복 실행한다.
- **그래프** (`graph.py`): 테스트 작성, 구현 루프, 리뷰를 노드로 잇고, 다음 노드를 코드가 정한다.
- **판정 기록** (`judge.py`): 리뷰어의 심각도 판정에 사람이 동의하는지 쌓는다. 나중에 eval의 정답으로 쓴다.

## 빠르게 시작하기

준비물은 아래 세 가지다. 외부 파이썬 패키지는 쓰지 않는다.

- `python3` (표준 라이브러리만 사용, 테스트는 `unittest`)
- `git` (회차 번호와 이력을 git 커밋에서 읽는다)
- `claude` CLI, 로그인된 상태 (`claude auth status`로 확인)

```bash
# 구현 루프만 돌리기 (이번 실행에서 최대 3회차)
MAX=3 ./loop.sh

# 그래프 전체 돌리기 (결정 → 테스트 → 구현 → 리뷰)
python3 graph.py

# 리뷰 결과 판정하기
python3 judge.py                         # 목록 보기
python3 judge.py 1 agree "메모"           # 1번 판정에 동의
python3 judge.py 2 disagree high "메모"   # 2번은 high여야 한다
```

새 요구사항을 넣으려면 `decisions.md`를 만들고 `python3 graph.py`를 실행한다. 파일 형식은 [사람이 하는 일](#사람이-하는-일)을 본다.

## 실행 흐름

### 전체 그래프

```mermaid
flowchart TD
    start([python3 graph.py]) --> guard{직전 review.json에<br/>미판정 원인이 있나}
    guard -- 있음 --> refuse([실행 거부, exit 1<br/>judge.py로 판정 먼저])
    guard -- 없음 --> dec{decisions.md가 있나}
    dec -- 있음 --> wt[write_tests<br/>LLM · tests/만 수정]
    dec -- 없음 --> impl
    wt --> red{check_red<br/>코드 · 테스트가 실패하나}
    red -- 이미 전부 통과 --> nored([NO_RED<br/>결정이 테스트에 담겼는지 사람이 확인])
    red -- 실패함 --> commit[테스트 커밋<br/>decisions.md 삭제]
    commit --> impl[implement<br/>loop.sh 실행, MAX=5]
    impl -- exit 1 --> stuck([STUCK<br/>사람이 확인])
    impl -- exit 0 --> rev[review<br/>LLM · 읽기 전용]
    rev -- high 있음 --> human([HUMAN<br/>review.json 검토 후 decisions.md 작성])
    rev -- high 없음 --> done([DONE<br/>low는 review.json에 기록])
    human -.-> judge[[judge.py로 판정]]
    done -.-> judge
    judge -.-> log[(judgments.jsonl)]
    log -.다음 리뷰 프롬프트에 포함.-> rev
```

### 구현 루프 한 회차 (`loop.sh`)

```mermaid
flowchart LR
    a[회차 번호 계산<br/>git의 iter 커밋 수 + 1] --> b{테스트 전부 통과?}
    b -- 예 --> ok([exit 0])
    b -- 아니오 --> c[claude -p PROMPT.md<br/>함수 하나 구현, progress.md에 한 줄]
    c --> d{tests/가 바뀌었나}
    d -- 예 --> e[tests/ 되돌림]
    d -- 아니오 --> f
    e --> f[git commit iter N]
    f --> g{이번 실행의 MAX 도달?}
    g -- 아니오 --> a
    g -- 예 --> stop([exit 1])
```

## 파일별 설명

### 실행 파일

**`loop.sh`** 는 구현 루프다.
- 환경 변수 `MAX`는 **이번 실행에서** 돌릴 회차 수다. 기본값은 10이다.
- 회차 번호는 `git log --grep='^iter '`로 센 커밋 수에 1을 더해 정한다. 그래서 여러 번에 나눠 실행해도 번호가 이어진다.
- 매 회차 시작 전에 테스트를 돌리고, 모두 통과하면 `exit 0`으로 끝낸다. 이 판정이 루프의 공식 판정이다. 에이전트의 자기 보고는 믿지 않는다.
- `claude -p`에는 `--permission-mode acceptEdits`와 `--allowedTools "Bash(python3 -m unittest:*)"`를 준다. 파일 수정과 테스트 실행만 할 수 있다.
- 회차가 끝나면 `tests/`가 바뀌었는지 확인하고, 바뀌었으면 되돌린다.
- 에이전트 응답은 `logs/iter-N.txt`에 남고, 변경은 `iter N` 커밋으로 남는다.

**`graph.py`** 는 그래프 실행기다. 노드는 함수이고, 각 함수가 다음 노드 이름을 돌려준다.

| 함수 | 종류 | 하는 일 |
|---|---|---|
| `write_tests()` | LLM 노드 | `decisions.md`를 읽고 테스트를 추가한다. 끝난 뒤 `src/`가 바뀌었으면 되돌리고 중단한다 |
| `check_red()` | 코드 노드 | 테스트를 돌려 실패하는지 본다. 실패하면 테스트를 커밋하고 `decisions.md`를 지운다. 모두 통과하면 `NO_RED`로 간다 |
| `implement()` | 루프 노드 | `MAX=5`로 `loop.sh`를 실행하고, 종료 코드로 다음 노드를 정한다 |
| `review()` | LLM 노드 | 읽기 전용 리뷰어를 실행하고 `review.json`을 쓴다. 실행 전후로 작업 트리가 바뀌었으면 되돌리고 중단한다. `high`가 하나라도 있으면 `HUMAN`, 없으면 `DONE`이다 |
| `review_prompt(include_known)` | 보조 | `REVIEW_PROMPT`(할 일), `REVIEW_POLICY.md`(기준, 주석 제외), 이전 판정 목록을 합친다. eval에서는 `include_known=False`로 판정 목록을 뺀다 |
| `known_causes()` | 보조 | `judgments.jsonl`에서 `cause_id`별로 가장 최근 판정을 모은다 |
| `unjudged()` | 보조 | 직전 `review.json`에서 아직 판정하지 않은 원인을 찾는다. 시작할 때 하나라도 있으면 실행을 거부한다 |

`REVIEW_SCHEMA`는 리뷰어의 답 모양을 정하는 JSON Schema다. `--json-schema`로 넘기며, Claude Code가 답이 이 모양을 따르도록 강제한다. `graph.py`는 응답 봉투의 `structured_output.issues`만 꺼내 `review.json`에 저장한다.

| 필드 | 읽는 쪽 | 설명 |
|---|---|---|
| `cause_id` | 코드 | 원인의 짧은 이름표. 판정 여부를 이 값으로 확인한다 |
| `severity` | 코드 | `high` 또는 `low`만 허용한다. 그래프가 이 값으로 분기한다 |
| `root_cause` | 사람 | 원인 설명. 같은 원인은 함수나 입력이 달라도 한 항목으로 묶는다 |
| `functions` | 사람 | 영향받는 함수 |
| `examples` | 사람 | 입력, 현재 출력, 기대 출력. 현재 출력은 리뷰어가 코드를 읽고 추론한 값이라 실행해서 확인해야 한다 |
| `severity_reason` | 사람 | 심각도 판정 근거. 사람이 판정할 때 읽는다 |

LLM 노드는 모두 `--max-budget-usd 2`를 건다.

**`judge.py`** 는 판정 기록 도구다. `review.json`의 항목마다 동의(`agree`)나 반대(`disagree`와 올바른 심각도)를 `judgments.jsonl`에 한 줄씩 덧붙인다. `review.json`은 다음 리뷰 때 덮어써지므로, 항목 전체를 판정과 함께 저장한다.

### 사람이 고치는 파일

**`PROMPT.md`** 는 구현 루프가 매 회차 `claude -p`에 주는 지시다. 한 회차에 함수 하나만 다루고, `progress.md`에 한 줄을 남기게 한다.

**`REVIEW_POLICY.md`** 는 리뷰어의 심각도 기준이다. 이 라이브러리의 사용자가 누구인지와 `high`/`low`의 정의를 적는다. 리뷰할 때마다 읽으므로 고치면 다음 리뷰부터 바로 적용된다. `<!-- -->` 주석 안은 사람용 안내라 리뷰어에게 보내지 않는다.

**`decisions.md`** (평소에는 없음) 는 사람이 내린 결정이다. 있으면 그래프가 `write_tests`부터 시작하고, 테스트로 옮겨지면 지운다. 예시는 아래와 같다.

```markdown
1. truncate: limit가 음수면 빈 문자열을 돌려준다.
   예) truncate("hello world", -2) == ""
   0 이상의 limit에 대한 기존 동작은 그대로 유지한다.
```

### 기록 파일

| 파일 | git | 쓰는 쪽 | 설명 |
|---|---|---|---|
| `progress.md` | 추적 | 구현 에이전트 | 회차마다 한 줄. 매 회차 새로 시작하는 에이전트의 기억이다 |
| `judgments.jsonl` | 추적 | `judge.py` | 사람의 판정이 쌓인다. 다음 리뷰의 참고 자료이고 나중에 eval의 정답이다. 덧붙이기만 한다 |
| `review.json` | 제외 | `graph.py` | 직전 리뷰 결과. 리뷰할 때마다 덮어쓴다 |
| `logs/iter-N.txt` | 제외 | `loop.sh` | 회차별 에이전트의 마지막 응답 |

### 라이브러리와 테스트

**`src/strutil.py`** 에는 `slugify`, `is_palindrome`, `word_count`, `camel_to_snake`, `truncate`, `caesar` 여섯 함수가 있다. 모두 루프가 구현했다. 사람이 이 파일을 직접 고치지 않는다.

**`tests/test_strutil.py`** 는 구현 루프의 검증기다. 처음 테스트와 한글 케이스 두 개는 루프 바깥에서 사람의 지시로 썼고, 이후 테스트는 `decisions.md`를 거쳐 `write_tests` 노드가 추가했다. 구현 루프 안에서는 수정이 금지된다.

## 사람이 하는 일

사람은 코드를 직접 쓰지 않고 세 가지만 한다.

| 무엇을 | 어디에 | 언제 |
|---|---|---|
| 무엇이 정답인가 | `decisions.md` | 새 요구사항이 생기거나 `HUMAN`에서 멈췄을 때 |
| 무엇이 중요한가 | `REVIEW_POLICY.md` | 리뷰어의 심각도 판정이 기대와 계속 어긋날 때 |
| 리뷰어 판정이 맞나 | `judge.py` → `judgments.jsonl` | 그래프가 `DONE`이나 `HUMAN`에서 멈춘 직후, 다음 실행 전 |

## 지켜야 할 규칙

다음 작업자나 에이전트가 이 장치를 고칠 때 깨면 안 되는 규칙이다.

1. **구현하는 쪽은 검증기를 고치지 않는다.** 구현 루프는 `tests/`를, 테스트 작성 노드는 `src/`를, 리뷰어는 어떤 파일도 바꾸지 않는다. 각각 실행 뒤 코드로 검사하고 되돌린다.
2. **분기는 코드가 한다.** LLM의 자기 보고로 다음 단계를 정하지 않는다. 종료 코드, 테스트 결과, 스키마로 강제한 `enum` 값으로만 분기한다.
3. **상태는 파일과 git에 둔다.** 회차 번호는 git 커밋 수에서, 에이전트의 기억은 `progress.md`에서, 판정은 `judgments.jsonl`에서 읽는다.
4. **`iter `로 시작하는 커밋 메시지는 루프만 쓴다.** 회차 번호를 이 커밋 수로 계산한다. 사람이 하는 커밋은 다른 접두어를 쓴다.
5. **`REVIEW_POLICY.md`에는 원칙만 적는다.** 구체적 사례의 정답은 `judgments.jsonl`에 둔다. 사례를 기준에 그대로 적으면 eval에서 리뷰어가 답을 외워 맞히게 된다.
6. **`judgments.jsonl`은 덧붙이기만 한다.** 같은 `cause_id`의 판정이 여러 개면 가장 최근 것이 쓰인다.

## 알려진 한계

- **진짜 샌드박스가 아니다.** 모든 에이전트가 같은 폴더, 같은 권한으로 돌아간다. 금지 규칙은 사후 검사와 되돌리기로 지킨다. 구현 에이전트가 `loop.sh`나 `graph.py`를 고치는 것은 막지 않는다.
- **`write_tests`와 `implement` 사이에 사람의 승인 단계가 없다.** 결정이 테스트로 잘 옮겨졌는지는 커밋된 diff를 보고 사후에 확인한다.
- **리뷰어의 `current_output`은 추론값이다.** 판정하기 전에 실제로 실행해서 확인하는 편이 안전하다.
- **`cause_id` 일치는 LLM에 달려 있다.** 리뷰어가 기존 원인을 새 이름으로 보고하면 미판정으로 나오고 그래프가 멈춘다. 그때는 판정하면서 메모에 기존 이름을 남긴다.
- **eval은 아직 없다.** `review_prompt(include_known=False)`와 `judgments.jsonl`이 그 재료다.
- **초기 이력의 흔적.** 회차 1, 2는 회차 번호를 고치기 전에 돌아서 커밋이 둘 다 `iter 1`이고, 회차 1의 로그는 남아 있지 않다.

## 의존 관계

이 저장소를 가져다 쓰는 다른 패키지는 없다. 독립된 실습 저장소다. 이 저장소가 쓰는 외부 요소는 `python3`, `git`, `claude` CLI뿐이다.

## 비용

`claude -p`는 로그인한 계정으로 실행된다. claude.ai 구독으로 로그인했다면 구독 사용량에서 차감되고, `ANTHROPIC_API_KEY`가 설정돼 있으면 API 요금이 청구될 수 있다. 출력의 `total_cost_usd`는 API 요금 기준 환산값이다. 실습 중 관찰한 값은 리뷰 한 번에 $0.2~0.4였다. 구현 회차의 비용은 `loop.sh`가 기록하지 않아 측정하지 않았다.
