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


class TestCaesar(unittest.TestCase):
    def test_shift_wraps_and_keeps_case(self):
        self.assertEqual(s.caesar("Xyz, abc!", 3), "Abc, def!")

    def test_roundtrip(self):
        self.assertEqual(s.caesar(s.caesar("Agent Loop", 7), -7), "Agent Loop")


if __name__ == "__main__":
    unittest.main()
