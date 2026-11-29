# Family Hub

A private system that runs in the house. It pulls sports schedules and team messages into one place the family owns. Phones are only a window into that system. A voice device can come later.

This folder is the project. On the machine it is called HomeBase. On GitHub the repo is [family-hub](https://github.com/nicholasrwilliams8162/family-hub).

## What is in this folder

- `CLAUDE.md` — working rules. Read it before changing anything.
- `client.py` — connects to an MCP server and lists its tools.
- `demo_server.py` — a practice server with fake tools.
- `tokens.py` — reads API tokens from the environment.
- `groupme_server.py` — lists GroupMe groups and recent messages.
- `gamechanger_server.py` — lists events from a GameChanger calendar link.
- `sportsengine_server.py` — lists SportsEngine organizations, teams, and events.
- `band_server.py` — lists BAND groups and recent posts.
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

## GroupMe

List the server's tools:

```bash
uv run client.py groupme_server.py
```

After `GROUPME_TOKEN` is set in `.env`:

```bash
uv run --env-file .env client.py groupme_server.py list_groups
uv run --env-file .env client.py groupme_server.py get_recent_messages group_id=123
```

## GameChanger

GameChanger has no public API. Paste one team's calendar link into `.env` as `GAMECHANGER_CALENDAR_URL`. In the phone app: team, gear, Schedule Sync, Copy Calendar Link.

```bash
uv run --env-file .env client.py gamechanger_server.py list_events
```

One link is one team. The screen to paste the link comes later, with the Control app.

## SportsEngine

This server reads the official API. It does not change teams or events. The token comes from API Settings in SportsEngine HQ. A normal parent login does not provide one.

```bash
uv run --env-file .env client.py sportsengine_server.py list_organizations
uv run --env-file .env client.py sportsengine_server.py list_teams organization_id=12345
uv run --env-file .env client.py sportsengine_server.py list_events organization_id=12345
uv run --env-file .env client.py sportsengine_server.py list_team_events team_id=TEAMID
```

## BAND

This server reads the official BAND API. It does not write posts. Register an app at [developers.band.us](https://developers.band.us/develop/guide/api), then use My Apps and Connect BAND account. Put the access token in `.env` as `BAND_ACCESS_TOKEN`.

```bash
uv run --env-file .env client.py band_server.py list_bands
uv run --env-file .env client.py band_server.py get_recent_posts band_key=BANDKEY
```

## Remote

```
git@github.com:nicholasrwilliams8162/family-hub.git
```
