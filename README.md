# Family Hub

A private system that runs in the house. It pulls sports schedules and team messages into one place the family owns. Phones are only a window into that system. A voice device can come later.

This folder is the project. On the machine it is called HomeBase. On GitHub the repo is [family-hub](https://github.com/nicholasrwilliams8162/family-hub).

## What is in this folder

- `CLAUDE.md` — working rules. Read it before changing anything.
- No application code yet.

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
- Keep tokens and passwords out of git. Use a local `.env` file.
- Build in order. First code step: a Python MCP client that can list tools.
- Local first. Family data stays on the home machine.

## Remote

```
git@github.com:nicholasrwilliams8162/family-hub.git
```
