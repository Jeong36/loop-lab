#!/bin/bash
# MAX: 이번 실행에서 돌릴 회차 수. 회차 번호는 git의 iter 커밋 수에서 이어 간다.
set -u
cd "$(dirname "$0")"
MAX=${MAX:-10}
mkdir -p logs

run_tests() { python3 -m unittest discover -s tests -t . 2>&1; }
done_iters() { git log --oneline --grep='^iter ' | wc -l | tr -d ' '; }

for k in $(seq 1 "$MAX"); do
  n=$(( $(done_iters) + 1 ))
  if run_tests >/dev/null; then
    echo "✅ 모든 테스트 통과 (총 $((n-1))회차 만에 완료)"
    exit 0
  fi
  echo "── 회차 $n (이번 실행 $k/$MAX) · 시작 상태: $(run_tests | tail -1) ──"

  claude -p "$(cat PROMPT.md)" \
    --permission-mode acceptEdits \
    --allowedTools "Bash(python3 -m unittest:*)" \
    > "logs/iter-$n.txt" 2>&1

  if [ -n "$(git status --porcelain -- tests/)" ]; then
    echo "🚫 에이전트가 tests/를 수정함 → 되돌림"
    git checkout -q -- tests/ && git clean -fdq tests/
  fi

  git add -A && git commit -qm "iter $n"
  echo "   커밋됨: $(tail -1 progress.md)"
done

echo "⚠️ 이번 실행의 최대 횟수($MAX) 도달. 사람이 확인할 차례"
exit 1
