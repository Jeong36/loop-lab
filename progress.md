# 진행 기록
(각 회차가 한 줄씩 추가한다)
- [1] slugify / 테스트 2개 통과 (11개 중 2 통과, 9 에러) / 남은 일: is_palindrome, word_count, camel_to_snake, truncate, caesar
- [2] is_palindrome / 테스트 2개 통과 (11개 중 4 통과, 7 에러) / 남은 일: word_count, camel_to_snake, truncate, caesar
- [3] word_count / 테스트 1개 통과 (11개 중 5 통과, 6 에러) / 남은 일: camel_to_snake, truncate, caesar
- [4] word_count (회귀 수정: 한글 단어 지원, 정규식을 [^\W_]+로 변경) / word_count 테스트 2개 통과 (12개 중 6 통과, 6 에러) / 남은 일: camel_to_snake, truncate, caesar
- [5] camel_to_snake / 테스트 2개 통과 (12개 중 8 통과, 4 에러) / 남은 일: truncate, caesar
- [6] truncate / 테스트 2개 통과 (12개 중 10 통과, 2 에러) / 남은 일: caesar
- [7] caesar / 테스트 2개 통과 (12개 중 12 통과, 0 에러) / 남은 일: 없음 (모든 함수 구현 완료)
- [8] slugify (회귀 수정: 한글 유지, 구분 정규식을 [\W_]+로 변경) / slugify 테스트 3개 통과 (13개 중 13 통과, 0 실패) / 남은 일: 없음
- [9] truncate (결정 1 반영: limit < 3이면 말줄임표 없이 limit 글자로 자름) / truncate 테스트 8개 모두 통과 (23개 중 19 통과, 4 실패) / 남은 일: word_count 축약형(결정 2: "don't", "it's"를 한 단어로) 테스트 4개
- [10] word_count (결정 2 반영: 축약형을 한 단어로, 정규식을 [^\W_]+(?:'[^\W_]+)*로 변경) / word_count 테스트 6개 모두 통과 (23개 중 23 통과, 0 실패) / 남은 일: 없음
- [11] word_count (결정 반영: 둥근 아포스트로피 ’를 '로 정규화한 뒤 매칭) / word_count 둥근 아포스트로피 테스트 4개 통과 (34개 중 30 통과, 4 실패) / 남은 일: truncate 음수 limit이면 빈 문자열 반환 (테스트 4개)
- [12] truncate (결정 반영: limit < 0이면 빈 문자열 반환) / truncate 음수 limit 테스트 4개 통과 (34개 중 34 통과, 0 실패) / 남은 일: 없음
