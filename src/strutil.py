import re


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def is_palindrome(text):
    raise NotImplementedError


def word_count(text):
    raise NotImplementedError


def camel_to_snake(name):
    raise NotImplementedError


def truncate(text, limit):
    raise NotImplementedError


def caesar(text, shift):
    raise NotImplementedError
