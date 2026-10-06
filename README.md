<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)">
    <img alt="Botkit" width="640" src="https://img.shields.io/badge/BOTKIT-v1.0-5865F2?style=for-the-badge&logo=discord&logoColor=white&labelColor=2C2F33">
  </picture>
</p>

<p align="center">
  <b>Turn a blank folder into a fully-featured Discord bot — no starter repo, no template, no paid APIs.</b>
</p>

<p align="center">
  <a href="#-what-is-this"><img alt="Docs" src="https://img.shields.io/badge/docs-4,317_lines-5865F2?style=flat-square"></a>
  <a href="#-file-index"><img alt="Files" src="https://img.shields.io/badge/files-1_runbook_and_1_checker-5865F2?style=flat-square"></a>
  <a href="#-architecture"><img alt="Architecture" src="https://img.shields.io/badge/arch-LLM_driven-F05032?style=flat-square&logo=openai&logoColor=white"></a>
  <a href="LICENSE"><img alt="License" src="https://img.shields.io/badge/license-MIT-green?style=flat-square"></a>
  <a href="#-quick-start"><img alt="Quick Start" src="https://img.shields.io/badge/start-60_seconds-22C55E?style=flat-square"></a>
</p>

<br>

```
                   ┌─────────────────────────────────┐
                   │                                 │
                   │     ✦  B O T K I T  ✦          │
                   │                                 │
                   │    ═══ ◇ ═════════ ◇ ═══      │
                   │                                 │
                   │  DISCORD BOTS FROM SCRATCH      │
                   │                                 │
                   │  ┌─────────────────────────┐    │
                   │  │ STATUS :: READY          │    │
                   │  │ TOKEN  :: YOURS TO MAKE  │    │
                   │  │ COGS   :: 8 PRODUCTION   │    │
                   │  │ MUSIC  :: READY TO ROCK  │    │
                   │  │ AI     :: FREE MODELS    │    │
                   │  └─────────────────────────┘    │
                   │                                 │
                   │  "it's not that you're dumb —   │
                   │   it's that nobody wrote it      │
                   │   down."                        │
                   │                                 │
                   └─────────────────────────────────┘
```

<br>

---

## ✦ What Is This?

**Botkit** is a one-document provisioning system that turns a blank folder into a
production-ready Discord bot. You don't need a starter repo, a scaffold, or any
prior experience — hand `BOTKIT.agent.md` to an AI coding agent and it builds
everything from scratch, one step at a time.

| File | What It Builds |
|---|---|
| **`BOTKIT.agent.md`** | A complete Discord bot with music, weather, AI chat, an AI server designer, reminders, polls, countdown timers, unit converter, a verification gate, an optional Textual dashboard for the running bot, and an optional persistent button-poll cog |

Everything runs on **free-tier models** via OpenRouter. Zero paid API keys required.

> **Already have a bot and just want the AI server designer?** That feature also ships
> as a standalone integration guide — see
> [ai-server-designer](https://github.com/Chimthuwu/ai-server-designer) — a heavier,
> 7-provider version meant to drop into a bot that already exists.

---

## ✦ Feature Grid

| Feature | Commands | How |
|---|---|---|
| 🎧 **Music** | `/play`, `/skip`, `/stop`, `/pause`, `/resume`, `/queue`, `/volume`, `/autoplay`, `/effects`, `/nowplaying` | yt-dlp → ffmpeg → Discord voice |
| 🌤️ **Weather** | `/weather <city>` | Open-Meteo free API — 24 WMO codes, dynamic embed colours |
| 🤖 **AI Chat** | `/aichat` + `@mention` | OpenRouter `:free` models, two toggleable personalities, per-channel config |
| 🧠 **AI Server Designer** | `/ai_server_design`, `/ai_category_design` | Describe a theme, LLM designs categories/channels/roles, dry-run preview before anything is built |
| 🛡️ **Verification** | `/verify`, `/verifystyle`, `/welcome-test` | Chatbot intro gate or password mode, private channels, anti-scam scanning, `SetPasswordModal` |
| ⏰ **Reminders** | `/remind 10m grab laundry` | Human-readable durations, DM delivery |
| ⏳ **Countdown** | `/countdown raid 30` | Live-updating embed that edits itself every second |
| 📊 **Polls** | `/poll "Best album?" Rumours Thriller` | Auto-reactions with 1️⃣2️⃣3️⃣, embed results |
| 🗳️ **Polls (add-on)** | `/poll … 30`, `/poll_end <id>`, `/poll_results <id>` | Button voting, one vote per person, live tally, auto-close, persisted to `data/polls.json` |
| 🔄 **Converter** | `/convert 100 c f` | km↔mi, kg↔lb, °C↔°F |
| 🖥️ **Live Console** | `python tui.py` | Textual dashboard — live event feed, server tree, ping/guild/user/CPU stats, now-playing panel, 12 themes, `ctrl+s` screenshot. Read-only. |

Music, AI chat, the AI server designer, the Live Console, and the full poll system are
opt-in — picked in Step 00 / Sub-Steps 00c–00e. Weather, verification, reminders, and the
remaining utility commands build for everyone. Turning the polls add-on on drops the
reaction `/poll` from the utilities cog, so exactly one `/poll` ever exists.

---

## ✦ Architecture

```
                    ┌────────────────────────────────────────┐
                    │                 Human                  │
                    │                                        │
                    │            "build me a bot"            │
                    └────────────────────────────────────────┘
                                         │
                                         ▼
                    ┌────────────────────────────────────────┐
                    │            AI CODING AGENT             │
                    │        (Buffy, Claude, Cursor…)        │
                    │                                        │
                    │  Reads BOTKIT.agent.md                 │
                    │  Walks human through steps             │
                    │  Writes all code inline                │
                    └────────────────────────────────────────┘
                                         │
                                         ▼
                    ┌────────────────────────────────────────┐
                    │            BOTKIT.agent.md             │
                    │                                        │
                    │  Step 00-06, create → test             │
                    │                                        │
                    │  Builds:                               │
                    │  • main.py                             │
                    │  • cogs/music                          │
                    │  • cogs/weather                        │
                    │  • cogs/ai_chat                        │
                    │  • cogs/server_designer                │
                    │  • cogs/reminders                      │
                    │  • cogs/utilities                      │
                    │  • cogs/polls  (optional)              │
                    │  • cogs/verification                   │
                    │  • tui.py  (optional live console)     │
                    └────────────────────────────────────────┘
                                         │
                                         ▼
                    ┌────────────────────────────────────────┐
                    │              DISCORD BOT               │
                    │                                        │
                    │  • 7+ feature cogs                     │
                    │  • Interactive panels                  │
                    │  • Colour-coded embeds                 │
                    │  • Anti-scam protection                │
                    │  • LLM server designer                 │
                    │  • Free-tier AI                        │
                    │  • Runs on a $0 budget                 │
                    └────────────────────────────────────────┘
```

---

## ✦ File Index

```
botkit/
│
├── README.md                  ← You are here
│
├── tools/check_runbook.py     ← Self-check: compiles every fence, guards the badge
│
└── BOTKIT.agent.md            ← Bot provisioning runbook (4,317 lines)
    ├── Step 00 — Intent (bot type, name, location, server designer / console / polls opt-ins)
    ├── Step 01 — Discord app creation (4 guided panels)
    ├── Step 02 — Dependencies (pip + ffmpeg)
    ├── Step 03 — Credential write (.env + .gitignore)
    ├── Step 04 — Bot skeleton (main.py + cog loader)
    ├── Step 04a — Music cog (yt-dlp + ffmpeg)
    ├── Step 04b — Weather cog (Open-Meteo, free)
    ├── Step 04c — AI Chat cog (OpenRouter :free)
    ├── Step 04d — Utilities (reminders, countdown, converter — polls move to 04h when it's on)
    ├── Step 04e — Verification (chatbot gate + anti-scam)
    ├── Step 04f — AI Server Designer cog (OpenRouter :free)
    ├── Step 04g — Live Console (tui.py — Textual dashboard, opt-in)
    ├── Step 04h — Polls cog (cogs/polls.py — button polls, opt-in)
    ├── Step 05 — First launch + feature verification
    └── Step 06 — System report
```

---

## ✦ Quick Start

### Build a bot from nothing

```
1. Open a terminal in an empty folder.
2. Invoke an AI coding agent with BOTKIT.agent.md.
3. Answer 6 questions the agent asks you.
4. Watch it write every file and guide you through setup.
5. python main.py
```

**Time to hello-world:** ~5 minutes.  
**Time to full-featured bot:** ~20 minutes.  
**Cost:** $0.00.  

### Already have a bot? Just want the AI server designer?

Botkit builds it in as part of the full runbook above. If you'd rather bolt it onto an
existing bot without touching the rest of Botkit, use the standalone
[ai-server-designer](https://github.com/Chimthuwu/ai-server-designer) repo instead —
same feature, heavier fallback chain, its own integration guide.

---

## ✦ Design Philosophy

### The UX Invariant

Every user-facing response is **polished**. No bare `message.channel.send("done")`.
That's a CLI — this is a Discord bot that real people use on their phones.

| Rule | Implementation |
|---|---|
| 🎨 **Embeds, always** | Title + emoji + themed colour + footer on every reply |
| 🎛️ **Views, not `!commands`** | `discord.ui.View` with `Button` for config; `ChannelSelect`/`RoleSelect` for pickers |
| 📝 **Modals, not text input** | `discord.ui.Modal` with `TextInput` for any multi-word entry |
| 🔇 **Ephemeral errors** | `ephemeral=True` on every failure — never broadcast errors |

### The Free-Tier Principle

Every API is free. No credit card. No trial that expires. No "first 1,000 free"
that runs out in a weekend. Open-Meteo is unlimited. OpenRouter `:free` models
have daily caps but rotate across 4+ providers.

### The Agent-First Promise

These aren't docs to read — they're runbooks to **execute**. An AI agent reads
the `.agent.md` file and becomes a provisioning wizard: asking the right questions,
creating the right files, collecting credentials safely, and running verification
tests. The human answers 6 questions and pastes one token.

### Checking the runbook

The runbook *is* the product — a typo in it ships a typo into the bot, so run the
self-check before committing a change to `BOTKIT.agent.md`:

```bash
python tools/check_runbook.py
```

It compiles every `python` block, flags any error path that isn't `ephemeral=True`,
compares this README's line-count claims against the real file, and checks that every
`load_extension()` has a block that writes that cog. Exit code 0 = clean. Stdlib only,
no network.

---

## ✦ Requirements

| Dependency | Why | Free? |
|---|---|---|
| **Python 3.10+** | discord.py runtime | ✓ |
| **discord.py** | Discord API wrapper | ✓ |
| **OpenRouter API key** | Free model access | ✓ (no card) |
| **ffmpeg** | Audio transcoding (music only) | ✓ |
| **yt-dlp** | YouTube audio extraction (music only) | ✓ |
| **textual** + **psutil** | Live Console TUI (`tui.py` only) | ✓ |

---

## ✦ The Runbook in Detail

### `BOTKIT.agent.md` — Step-by-step flow

```
✦ STEP 00 — INTENT
  └─ Ask: what kind of bot? (full / AI-only / lightweight)
  └─ Ask: where does it live?
  └─ Ask: what's its name?
  └─ Ask: want the AI server designer too? (Sub-Step 00c)
  └─ Ask: want the live terminal dashboard? (Sub-Step 00d)
  └─ Ask: want the full poll system? (Sub-Step 00e)

✦ STEP 01 — DISCORD SETUP
  └─ Panel 1: Create app (link)
  └─ Panel 2: Get token (link)
  └─ Panel 3: Get Client ID (link)
  └─ Panel 4: Generate invite link

✦ STEP 02 — DEPENDENCIES
  └─ pip install everything
  └─ ffmpeg PATH check

✦ STEP 03 — CREDENTIAL WRITE
  └─ .gitignore check
  └─ .env creation
  └─ 💀 Never prints the token

✦ STEP 04 — BOT SKELETON
  └─ main.py written inline

✦ STEPS 04a–04h — COGS + CONSOLE + POLLS
  └─ Each cog written inline as a complete file
  └─ Each cog built to the UX Directive
  └─ Each cog tested in Step 05
  └─ 04f (AI server designer) skipped unless opted into at Sub-Step 00c
  └─ 04g (tui.py live console) skipped unless opted into at Sub-Step 00d
  └─ 04h (polls cog) skipped unless opted into at Sub-Step 00e

✦ STEP 05 — FIRST LAUNCH
  └─ python main.py
  └─ Feature-by-feature test checklist

✦ STEP 06 — SYSTEM REPORT
  └─ What was built
  └─ File tree
  └─ What's free, what's not
```

### AI Server Designer — request flow

```
Admin runs /ai_server_design or /ai_category_design
    │
    ▼
Modal (theme + optional tone)
    │
    ▼
LLM generates JSON — categories + channels + roles
    │
    ▼
Dry-run preview (Approve / Cancel)
    │
    ▼
Approve → creates real Discord roles, categories, and channels
```

---

## ✦ Why Agent-Executable Runbooks?

Traditional docs explain concepts. Agent-executable runbooks **perform actions**.

An `.agent.md` file is a script written in natural language. It contains:

- **Prompts** for the human (one at a time, with framed boxes and lettered options)
- **Guardrails** (invariants that halt execution if violated)
- **File contents** (every line of code written inline, not "go find this elsewhere")
- **Verification steps** (test commands the agent runs after building)
- **Error recovery** (permission failures → elevated terminal walkthrough)

The agent doesn't describe how to build the bot — it **builds the bot** while the
human watches and answers occasional questions.

---

## ✦ Credits

Built for the Fallback Discord bot project.

```
    ✦  B O T K I T
    │
    ◇  designed for AI agents
    │
    ◈  built for humans
    │
    ◎  runs on free APIs
    │
    ✓  ships today

    (ﾉ◕ヮ◕)ﾉ*:･ﾟ✧
```