# 사람의 결정 (review.json 검토 결과)

1. truncate: limit가 3보다 작으면 말줄임표 없이 본문만 limit 글자로 자른다.
   예) truncate("hello world", 2) == "he", truncate("hello world", 0) == ""
   limit가 3 이상일 때의 기존 동작("hello world", 8 → "hello...")은 그대로 유지한다.

2. word_count: 영어 축약형(don't, it's)은 아포스트로피를 포함한 한 단어로 센다.
   예) word_count("Don't stop") == {"don't": 1, "stop": 1}
   기존 동작(한글 단어 지원, 구두점 무시)은 그대로 유지한다.
