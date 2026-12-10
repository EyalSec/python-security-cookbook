import re

# VULNERABLE: (\w+\s?)+ can split a run of letters in exponentially many ways,
# and the regex engine tries them all when the end of the text does not match
WORDS = re.compile(r"^(\w+\s?)+$")


def is_valid_title(text: str) -> bool:
    return bool(WORDS.match(text))
