"""Read API tokens from the environment.

uv does not load .env on its own. Start a program with:
    uv run --env-file .env python tokens.py
"""

import os
import sys


def require_token(name: str) -> str:
    """Return one token. Stop if it is missing.

    The value stays in memory for the API call. Do not print it.
    """
    value = os.environ.get(name, "").strip()
    if not value:
        print(
            f"Missing {name}. Copy .env.example to .env, set the value, "
            "and start the program with: uv run --env-file .env ...",
            file=sys.stderr,
        )
        raise SystemExit(1)
    return value


def main() -> None:
    name = "GROUPME_TOKEN"
    if os.environ.get(name, "").strip():
        print(f"{name} is set.")
        return
    print(
        f"{name} is empty. Add it to .env, then run:\n"
        "  uv run --env-file .env python tokens.py",
        file=sys.stderr,
    )
    raise SystemExit(1)


if __name__ == "__main__":
    main()
