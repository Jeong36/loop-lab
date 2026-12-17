# 사람의 결정 (review.json 두 번째 검토 결과)

1. word_count: 둥근 아포스트로피(’, U+2019)도 곧은 아포스트로피(')와 똑같이 취급한다.
   결과 키는 곧은 아포스트로피로 통일한다.
   예) word_count("Don’t stop") == {"don't": 1, "stop": 1}
   예) word_count("don't Don’t") == {"don't": 2}

2. truncate: limit가 음수면 빈 문자열을 돌려준다.
   예) truncate("hello world", -2) == "", truncate("", -1) == ""
   0 이상의 limit에 대한 기존 동작은 그대로 유지한다.
