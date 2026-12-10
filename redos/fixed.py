import re

# FIXED: each character can match in exactly one way, so the match is linear
WORDS = re.compile(r"^\w+(\s\w+)*\s?$")
MAX_LENGTH = 200


def is_valid_title(text: str) -> bool:
    # FIXED: and input is capped before any pattern sees it
    return len(text) <= MAX_LENGTH and bool(WORDS.match(text))
