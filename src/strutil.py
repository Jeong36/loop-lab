import re


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def is_palindrome(text):
    chars = [c for c in text.lower() if c.isalnum()]
    return chars == chars[::-1]


def word_count(text):
    counts = {}
    for word in re.findall(r"[a-z0-9]+", text.lower()):
        counts[word] = counts.get(word, 0) + 1
    return counts


def camel_to_snake(name):
    raise NotImplementedError


def truncate(text, limit):
    raise NotImplementedError


def caesar(text, shift):
    raise NotImplementedError
