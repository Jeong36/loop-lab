import re


def slugify(text):
    return re.sub(r"[\W_]+", "-", text.lower()).strip("-")


def is_palindrome(text):
    chars = [c for c in text.lower() if c.isalnum()]
    return chars == chars[::-1]


def word_count(text):
    counts = {}
    for word in re.findall(r"[^\W_]+(?:'[^\W_]+)*", text.lower().replace("\u2019", "'")):
        counts[word] = counts.get(word, 0) + 1
    return counts


def camel_to_snake(name):
    name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
    name = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    return name.lower()


def truncate(text, limit):
    if limit < 0:
        return ""
    if len(text) <= limit:
        return text
    if limit < 3:
        return text[:limit]
    return text[: limit - 3] + "..."


def caesar(text, shift):
    out = []
    for c in text:
        if "a" <= c <= "z":
            out.append(chr((ord(c) - ord("a") + shift) % 26 + ord("a")))
        elif "A" <= c <= "Z":
            out.append(chr((ord(c) - ord("A") + shift) % 26 + ord("A")))
        else:
            out.append(c)
    return "".join(out)
