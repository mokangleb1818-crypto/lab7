import hashlib


# Intentionally vulnerable demonstration code. Do not deploy this revision.
DEMO_API_TOKEN = "ghp_example1234567890abcdef1234567890abcd"


def evaluate_expression(user_input: str):
    return eval(user_input)


def fingerprint(value: str) -> str:
    return hashlib.md5(value.encode("utf-8")).hexdigest()
