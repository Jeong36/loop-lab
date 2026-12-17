import unittest
from src import strutil as s


class TestSlugify(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(s.slugify("Hello World"), "hello-world")

    def test_strips_symbols_and_collapses(self):
        self.assertEqual(s.slugify("  Loop & Graph!!  2026 "), "loop-graph-2026")

    def test_keeps_korean(self):
        self.assertEqual(s.slugify("루프 엔지니어링: Loop!"), "루프-엔지니어링-loop")


class TestIsPalindrome(unittest.TestCase):
    def test_ignores_case_and_spaces(self):
        self.assertTrue(s.is_palindrome("Never odd or even"))

    def test_false(self):
        self.assertFalse(s.is_palindrome("agent"))


class TestWordCount(unittest.TestCase):
    def test_counts_lowercased_words(self):
        self.assertEqual(s.word_count("a B a, b! c"), {"a": 2, "b": 2, "c": 1})

    def test_counts_korean_words(self):
        self.assertEqual(s.word_count("루프 그래프, 루프! Loop"), {"루프": 2, "그래프": 1, "loop": 1})

    # 결정 2: 축약형은 아포스트로피를 포함한 한 단어
    def test_contraction_is_one_word(self):
        self.assertEqual(s.word_count("Don't stop"), {"don't": 1, "stop": 1})

    def test_its_contraction(self):
        self.assertEqual(s.word_count("it's fine"), {"it's": 1, "fine": 1})

    def test_contraction_lowercased_and_punctuation_ignored(self):
        self.assertEqual(s.word_count("Don't, DON'T! don't."), {"don't": 3})

    def test_contraction_with_korean_and_punctuation(self):
        self.assertEqual(
            s.word_count("루프, don't stop! 루프"),
            {"루프": 2, "don't": 1, "stop": 1},
        )

    # 사람 결정 1: 둥근 아포스트로피(U+2019)는 곧은 아포스트로피와 같고, 키는 곧은 것으로 통일
    def test_curly_apostrophe_contraction_is_one_word(self):
        self.assertEqual(s.word_count("Don\u2019t stop"), {"don't": 1, "stop": 1})

    def test_curly_and_straight_apostrophe_merge_into_one_key(self):
        self.assertEqual(s.word_count("don't Don\u2019t"), {"don't": 2})

    def test_result_keys_never_contain_curly_apostrophe(self):
        result = s.word_count("it\u2019s Don\u2019t rock\u2019n\u2019roll")
        self.assertEqual(result, {"it's": 1, "don't": 1, "rock'n'roll": 1})
        for key in result:
            self.assertNotIn("\u2019", key)

    def test_curly_apostrophe_at_word_edges_is_not_part_of_word(self):
        # 곧은 아포스트로피처럼, 단어 앞뒤에 붙은 것은 단어에 포함되지 않는다
        self.assertEqual(s.word_count("\u2019loop\u2019 'loop'"), {"loop": 2})

    def test_curly_apostrophe_with_korean_and_punctuation(self):
        self.assertEqual(
            s.word_count("루프, DON\u2019T! don't. 루프"),
            {"루프": 2, "don't": 2},
        )


class TestCamelToSnake(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(s.camel_to_snake("loopEngineering"), "loop_engineering")

    def test_acronym(self):
        self.assertEqual(s.camel_to_snake("parseHTTPResponse"), "parse_http_response")


class TestTruncate(unittest.TestCase):
    def test_short_text_unchanged(self):
        self.assertEqual(s.truncate("hi", 10), "hi")

    def test_adds_ellipsis_within_limit(self):
        self.assertEqual(s.truncate("hello world", 8), "hello...")

    # 결정 1: limit < 3 이면 말줄임표 없이 limit 글자로 자른다
    def test_limit_below_3_cuts_without_ellipsis(self):
        self.assertEqual(s.truncate("hello world", 2), "he")

    def test_limit_zero_is_empty(self):
        self.assertEqual(s.truncate("hello world", 0), "")

    def test_limit_one(self):
        self.assertEqual(s.truncate("hello world", 1), "h")

    def test_result_never_exceeds_limit(self):
        for limit in range(0, 12):
            with self.subTest(limit=limit):
                self.assertLessEqual(len(s.truncate("hello world", limit)), limit)

    def test_limit_3_keeps_ellipsis(self):
        self.assertEqual(s.truncate("hello world", 3), "...")

    def test_short_text_with_small_limit_unchanged(self):
        self.assertEqual(s.truncate("hi", 2), "hi")

    # 사람 결정 2: limit가 음수면 빈 문자열
    def test_negative_limit_returns_empty(self):
        self.assertEqual(s.truncate("hello world", -2), "")

    def test_negative_limit_on_empty_text(self):
        self.assertEqual(s.truncate("", -1), "")

    def test_limit_minus_one_is_empty(self):
        # 음수 경계: -1 은 마지막 글자만 빼는 슬라이스가 아니라 빈 문자열이어야 한다
        self.assertEqual(s.truncate("hello world", -1), "")

    def test_negative_limit_on_short_text_is_empty(self):
        self.assertEqual(s.truncate("hi", -1), "")

    def test_any_negative_limit_is_empty(self):
        for text in ["", "a", "hi", "hello world"]:
            for limit in range(-15, 0):
                with self.subTest(text=text, limit=limit):
                    self.assertEqual(s.truncate(text, limit), "")

    def test_non_negative_limits_keep_existing_behavior(self):
        # 0 이상 경계에서는 기존 동작 유지
        self.assertEqual(s.truncate("hello world", 0), "")
        self.assertEqual(s.truncate("hello world", 1), "h")
        self.assertEqual(s.truncate("hello world", 3), "...")
        self.assertEqual(s.truncate("hello world", 11), "hello world")


class TestCaesar(unittest.TestCase):
    def test_shift_wraps_and_keeps_case(self):
        self.assertEqual(s.caesar("Xyz, abc!", 3), "Abc, def!")

    def test_roundtrip(self):
        self.assertEqual(s.caesar(s.caesar("Agent Loop", 7), -7), "Agent Loop")


if __name__ == "__main__":
    unittest.main()
