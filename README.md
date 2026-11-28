# Family Hub

A private system that runs in the house. It pulls sports schedules and team messages into one place the family owns. Phones are only a window into that system. A voice device can come later.

This folder is the project. On the machine it is called HomeBase. On GitHub the repo is [family-hub](https://github.com/nicholasrwilliams8162/family-hub).

## What is in this folder

- `CLAUDE.md` — working rules. Read it before changing anything.
- `client.py` — connects to an MCP server and lists its tools.
- `demo_server.py` — a practice server with fake tools.
- `tokens.py` — reads API tokens from the environment.
- `.env.example` — token names. Copy it to `.env` and fill in the values.

## Design docs

These stay in the parent folder, next to HomeBase. They are not in git yet.

- Vision and architecture
- App design
- Voice assistant (later)
- Product overview
- `walkthrough/index.html` — the build phases, in order

## How we work

- Write simply. Short sentences.
- Ask before every commit, push, or deploy.
- Keep tokens and passwords out of git. Use a local `.env` file. See Tokens below.
- Build in order. First code step: a Python MCP client that can list tools.
- Local first. Family data stays on the home machine.

## Tokens

Copy the example, then put each real value only in `.env`:

```bash
cp .env.example .env
chmod 600 .env
```

`chmod 600` means only your user can read the file. Check a name without printing the value:

```bash
uv run --env-file .env python tokens.py
```

## Remote

```
git@github.com:nicholasrwilliams8162/family-hub.git
```
