# Family Hub

A private system that runs in the house. It pulls sports schedules and team messages into one place the family owns. Later it can answer questions and support a local voice device.

You are helping build this. Write like you are talking to a developer intern in their first month.

## How to talk

- Short sentences. Plain words. One idea at a time.
- The first time you use a technical term, say what it means.
- Keep answers short. No long intros. No recap of the whole project.
- Say what you changed, how to try it, and what still needs a yes.

## Use tokens carefully

This project is not on the highest plan. Every session loads this file, so keep it short. Spend tokens on the task, not on looking around.

- Answer in a few sentences. Do not restate the plan, the architecture, or these rules.
- Do one task. Do not start the next phase because it seems related.
- Search first. Open only the file and the line range you need. Do not read a whole PDF or the walkthrough again unless the decision depends on it.
- Do not paste logs, file contents, or command output back to the user. Quote the one line that matters.
- Do not launch subagents, extra docs, or a wide search for a small change.
- If the same command failed once, read the error and fix it. Do not repeat the search.
- Edit the lines that change. Do not rewrite a whole file to change a few lines.
- If a guess would burn a long wrong attempt, ask one short question instead.
- Do not add files the user did not ask for. A new markdown note needs a reason.
- When the hub calls a model, send only the question and the tool result it needs. Do not send a full message history or a full schedule "just in case." Prefer the local model.

## Stop and ask first

Do not do any of these unless the user clearly says yes in this conversation:

- `git commit`
- `git push`, or any other push
- Deploy, publish, sideload, or install onto a phone or an always-on machine
- Open the hub to the internet
- Turn on a cloud model, or send family data outside the house
- Delete files, branches, or stored family data
- Save a real token, or connect a real external account

A past "yes" does not cover the next time. Ask again.

When you need approval, do three things and then wait:

1. Show the exact command.
2. Say what it will do, in one or two sentences.
3. Say whether it touches git, a deploy, or family data.

Never force-push. Never rewrite history that is already on a remote.

## Secrets

- API tokens and passwords go in environment variables or a local `.env` file.
- `.env` stays out of git. See `.gitignore`.
- Never put a token in code, in this file, in a commit, or in chat.
- If a command would print a secret, stop and redact it.

## What the pieces are

The hub is the center. Phones and a future voice device are only windows into it.

- **MCP server** — a small program that offers tools. Example: "get my GroupMe messages."
- **MCP client** — the code that connects to those servers and calls the tools.
- **Agent harness** — the loop that asks a language model what to do, runs the tools, and repeats until it has an answer.
- **Backend** — a small local web service (FastAPI) so a phone can talk to the hub. This comes later.
- **Family app and Control app** — what people see. These come after the agent works in the terminal.

MCP (Model Context Protocol) is a standard way for the agent to discover and call tools. A new sports or message app is a new MCP server. Leave the agent harness alone when you add one.

## Build order

Do these in order. Do not skip ahead to the iOS app, voice, or the admin screen.

1. Be able to explain the pieces above.
2. A Python MCP client that can list tools. Use the official MCP SDK.
3. A GroupMe MCP server: list groups, get recent messages. Token stays in an environment variable.
4. An agent harness that can answer "What's new in my groups?"
5. More sources, a simple local store, and a FastAPI backend with basic auth. SportsEngine is the next source after GroupMe. Prefer official APIs.
6. Family app (calendar, messages, chat) and a simple Control screen (connections, status, local vs cloud model).

Get steps 3 and 4 working on a laptop before worrying about an always-on machine.

Voice, router controls, and home automation wait until schedules and messages are reliable.

Each step should leave something that runs. Say what the checkpoint is before you call a step done.

## Privacy rules

- Local first. Schedules and messages live on the hub.
- Use a cloud model only when the user turns that on.
- Pull only the data the family actually needs.
- Tokens live on the hub, not in a phone app.
- Reading a schedule or a message is fine.
- Any action that changes something (pause internet, change a device, send a message) needs a second confirmation.
- Prefer official APIs. If a service has no public API, stop and ask before trying another method.
- Do not send family data to a third party unless the user chose that on purpose.
- Process voice audio and drop it. Do not store raw audio.

## How to change code

- Change only what was asked.
- Keep each change small enough to explain in a few sentences.
- Match the style of the code around it.
- After a change, say how to run it and what "done" looks like.
- If something breaks, write down what broke and how it was fixed.
- Do not add a new dependency, service, or screen unless the task needs it.

## This machine

This Mac is used remotely. Do not reboot it. Do not stop the Claude remote session or its LaunchAgent. Do not change `~/.ssh`, `~/.zprofile`, sleep settings, or LaunchAgents unless the user asks.

Do not run `rm -rf` on a path that comes from a variable unless that variable is checked first.

## Read these before a big decision

These files sit in the parent folder. They are not in git yet.

- `../Family_Hub_Vision_Architecture.pdf` — why the system exists and how the pieces fit
- `../Family_Hub_App_Design_Document.pdf` — family app and admin screens
- `../Family_Hub_Voice_Assistant_Integration.pdf` — voice, later
- `../Family_Hub_Product_Overview_GTM.pdf` — who it is for
- `../walkthrough/index.html` — the build phases in plain language

Guiding question for every decision: does this help the family own more of its own information, or does it create a new dependency?

## Where we are

This folder is the project. The remote is `git@github.com:nicholasrwilliams8162/family-hub.git`. There is no application code yet.

The first build step in the walkthrough is a Python project with the official MCP SDK, and a client that can list tools from a server. Wait for the user to name the task before starting it.
