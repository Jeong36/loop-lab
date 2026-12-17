#!/bin/bash
set -u
cd "$(dirname "$0")"
MAX=${MAX:-10}
mkdir -p logs

run_tests() { python3 -m unittest discover -s tests -t . 2>&1; }

for i in $(seq 1 "$MAX"); do
  if run_tests >/dev/null; then
    echo "✅ 모든 테스트 통과 (회차 $((i-1))번 만에 완료)"
    exit 0
  fi
  echo "── 회차 $i / $MAX · 시작 상태: $(run_tests | tail -1) ──"

  claude -p "$(cat PROMPT.md)" \
    --permission-mode acceptEdits \
    --allowedTools "Bash(python3 -m unittest:*)" \
    > "logs/iter-$i.txt" 2>&1

  if [ -n "$(git status --porcelain -- tests/)" ]; then
    echo "🚫 에이전트가 tests/를 수정함 → 되돌림"
    git checkout -q -- tests/ && git clean -fdq tests/
  fi

  git add -A && git commit -qm "iter $i"
  echo "   커밋됨: $(tail -1 progress.md)"
done

echo "⚠️ 최대 횟수($MAX) 도달. 사람이 확인할 차례"
exit 1
