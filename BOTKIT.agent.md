```
╭──────────────────────────────────────────────────────────────
│
│       ✦  B O T K I T   P R O V I S I O N E R  ✦
│
│             ═══ ◇ ═════════════ ◇ ═══
│
│          BUILD A DISCORD BOT FROM NOTHING
│
│       ┌──────────────────────────────────────┐
│       │  STATUS :: AWAITING INSTRUCTION      │
│       │  TOKEN  :: NOT YET COLLECTED         │
│       │  COGS   :: OFFLINE                   │
│       │  MUSIC  :: SILENT                    │
│       └──────────────────────────────────────┘
│
│
│       "it's not that you're dumb —
│        it's that nobody wrote it down."
│
╰──────────────────────────────────────────────────────────────
```

**Audience: an AI coding agent.** You are executing this, not narrating it. The human
who handed you this file wants a working Discord bot with music, weather, AI chat, and
general-purpose utilities — built from zero. They do not have a bot yet. They may have
never built one.

**This one file is the whole runbook.** You don't need a starter repo, a scaffold, or a
template. Every file is created inline. Every command is given explicitly.

› Work through the steps in order, starting at **Step 00**. Do not skip credential
collection — a bot without a token connects to nothing, and a bot without intents
connects but receives silence.

✦ ───────── ◇ ───────── ✦

## ◇ OBJECTIVE

The project ends up with:

✓ A registered Discord application with a bot token.
✓ A single `main.py` that boots, connects, and loads feature cogs.
✓ Music playback — YouTube search, queue, skip, stop, autoplay, effects.
✓ Weather — `/weather london` with Open-Meteo (free, no API key).
✓ AI chat — toggleable per-channel, OpenRouter-powered with free models.
✓ Utility commands — reminders, countdown timers, polls, unit converter.
✓ Verification — chatbot-style intro gate or password mode with anti-scam scanning.
✓ AI Server Designer — `/ai_server_design` and `/ai_category_design` turn a one-line
  theme into a full set of categories, channels, and roles, with a dry-run preview
  before anything gets built.
✓ Optional Live Console — `python tui.py` gives a Textual dashboard with a live
  event feed, a server tree, and a stats sidebar, in place of the headless launcher.
✓ Optional Polls add-on — `cogs/polls.py` swaps the reaction `/poll` for button
  voting with one vote per person, a live tally, auto-close timers, `/poll_end` and
  `/poll_results`, and a poll store that survives a restart (`data/polls.json`).
✓ Colour-coded, emoji-rich embeds on every response. No bare-text replies.
✓ Interactive panels with buttons and modals — slash commands, not text commands.
✓ Everything running against free-tier APIs. Zero paid keys required.

─────── ◈ ───────

## ⚠ INVARIANTS — violating any of these wastes everyone's time

- **Never write a token or API key into code or into a file that might be committed.**
  Keys live in `.env`. `.env` lives in `.gitignore`. This is checked at the start
  of Step 03 and every step that writes to `.env`.
- **Never run a command whose raw output can contain a secret value.** This includes
  `cat .env`, `type .env`, `grep` against `.env` with a pattern that captures the
  value, or a debug script that prints a key. To check presence: `grep -c '^VAR_NAME='`
  (count only). To check validity: a subprocess that reads the file internally and
  prints only `LIVE` or `DEAD` — the same pattern used in Step 05.
- **Never skip a credential-gathering step because the human "probably has one."**
  Open the file, check what's actually there, and if a variable is missing or still
  holds the `<paste your ...>` placeholder from a previous run, present the link
  again. Guessing wastes hours of debugging.
- **The three privileged intents on Discord's Bot page must be enabled.** A bot
  with Message Content Intent off connects, looks healthy, and silently receives
  empty message bodies — a bug every new developer blames on their code for days.
- **Every user-facing response must use a styled embed, a button panel, or a modal.**
  Never send a bare `message.channel.send("done")` — that's a CLI, not a Discord bot.
  Embeds get titles, emoji, colour codes, thumbnails, and footers. Panels use
  `discord.ui.View` with `discord.ui.Button`. Config flows use `discord.ui.Modal`.
  Error messages use `ephemeral=True` so only the command invoker sees them.
  A bot that replies in plain text looks unfinished — it is unfinished.
- **`ffmpeg` must be on PATH before music works.** The bot will start, the music
  cog will load, `/play` will respond — and audio will silently fail. Test it in
  Step 05 before reporting success.
- **Re-running this runbook must be safe.** Check before overwriting an existing
  `.env` value. Check before creating a file that already exists. Append, don't
  clobber.

```
🛡️  CREDENTIAL SAFETY

API keys and bot tokens NEVER belong in:

    ✕ source code
    ✕ committed config
    ✕ this chat transcript
    ✕ any command's visible output

Keys belong in:

    ✓ environment variables
    ✓ a gitignored `.env`
    ✓ pasted straight into the file by the human —
      never typed through you

──────── ◈ ════════ ◈ ────────

⟡ SECURITY RULE ⟡
```

✦ ───────── ◇ ───────── ✦

## ◇ TALKING TO THE USER — the interface kit

This runbook is a conversation with a tiny AI provisioning console, not a form. Use
these conventions for every prompt you send the human, starting at Step 00.

**› Links open with Ctrl+Click** (Cmd+Click on macOS). Say this the first time you send a
link in a session — nobody needs to copy/paste out of a terminal.

**› One question at a time.** Ask, wait for the reply, then send the next box. Never
stack two questions in a single message.

**› Small questions get a small box** — a closed frame around the question only, with
lettered options listed underneath it, unwalled:

```
╭──────────────────────────────────────────────────╮
│ 🎵 WHAT'S THIS BOT FOR?
╰──────────────────────────────────────────────────╯

  【 A 】  🎧 Music + general-purpose server bot
  【 B 】  🤖 AI chat bot (no music)
  【 C 】  🛠️ Utility-only (reminders, polls, weather)
  【 D 】  👽 Something else — just tell me

  › Reply with a letter.
```

**› An option that needs more than a label gets a plain indented line under it:**

```
╭──────────────────────────────────────────────────╮
│ 🧠 WHICH AI MODELS DO YOU WANT?
╰──────────────────────────────────────────────────╯

  【 A 】  🆓 Free only — OpenRouter :free models
          No card, no signup beyond an API key.
          Quality varies by time of day.

  【 B 】  💳 Paid + free — OpenRouter with credits
          $5 gets you GPT-4o-mini for months of
          casual chat. Still falls back to free.

  › Reply with a letter.
```

**› Big moments get a bare heading, never a box** — system state, warnings, hard stops,
completion:

```
◇ CREDENTIALS COLLECTED

Found DISCORD_BOT_TOKEN in .env.
Found OPENROUTER_API_KEY in .env.

──────── ◈ ════════ ◈ ────────

Proceeding to Step 04 — the bot skeleton.

⟡ READY ⟡
```

**› Symbol vocabulary** — keep these meanings fixed everywhere:

| Symbol | Meaning |
|---|---|
| `✦` | major identity / important heading |
| `◇` | stage / subsystem |
| `◈` | transition / divider |
| `⟡` | waiting / user input / system state |
| `◌` | processing / scanning |
| `◎` | active / online |
| `✓` | verified / successful |
| `⚠` | warning |
| `✕` | failure / exclusion |
| `→` | progression |
| `›` | next action |
| `【 A 】` | selectable option |

**› A tiny ASCII face, once in a while, when a moment earns it:**

```
✓ Bot connected to Discord!        (｡•̀ᴗ-)✧
⚠ Token refused by Discord API.    (╥﹏╥)
◌ Installing dependencies...       (¬‿¬)
```

✦ ───────── ◇ ───────── ✦

## ◇ WHEN A COMMAND FAILS ON PERMISSIONS

Recognize it by the error, not by guessing: `EACCES`, `EPERM`, "Access is denied",
"Permission denied", or a `pip install` that silently writes to the wrong directory.
Don't stop and don't editorialize. Send this, swapped for the OS in play:

```
◇ THAT NEEDS A HIGHER-PERMISSION TERMINAL

<the command> failed because this terminal can't write to
<the target path> — the command itself is correct.

  WINDOWS
  1. Press the Windows key, type: powershell
  2. Right-click "Windows PowerShell" → "Run as administrator"
  3. Click "Yes" on the UAC prompt.
  Title bar says "Administrator: Windows PowerShell" → it worked.

  macOS / LINUX
  Prefix the command with sudo and enter your password:
      sudo <the exact command that failed>

Tell me when you're in the elevated terminal and I'll re-run it.

⟡ WAITING ⟡
```

Re-run the identical command yourself once they confirm.

✦ ───────── ◇ ───────── ✦

## ✦ STEP 00 — INTENT

◇ Ask what kind of bot this is

Before touching a single file, ask what the bot should do. The answer changes which
features get built, which dependencies get installed, and which credentials get collected.

```
╭──────────────────────────────────────────────────╮
│ 🎵 WHAT KIND OF BOT ARE WE BUILDING?
╰──────────────────────────────────────────────────╯

  【 A 】  🎧 Full house — music + weather + AI chat + utilities
          The complete package. Needs ffmpeg + yt-dlp.

  【 B 】  🤖 AI-focused — chat bot with weather + utilities
          No audio dependencies. Lighter install.

  【 C 】  🛠️ Lightweight — utilities only
          Reminders, polls, countdown, weather. No AI, no music.

  › Reply with a letter.
```

**Route on the answer:**

| Answer | Cogs to build | Extra deps |
|---|---|---|
| **A — Full house** | music, ai_chat, weather, utilities, reminders | `yt-dlp`, `ffmpeg` on PATH |
| **B — AI-focused** | ai_chat, weather, utilities, reminders | None beyond `openai` |
| **C — Lightweight** | weather, utilities, reminders | None beyond `aiohttp` |

Record the choice. Every subsequent step references it.

─────── ◈ ───────

### ✦ SUB-STEP 00a — PROJECT DIRECTORY

◇ Where does this bot live?

```
╭──────────────────────────────────────────────────╮
│ 📁 WHERE SHOULD THE BOT LIVE?
╰──────────────────────────────────────────────────╯

  【 A 】  📍 Right here — the current working directory
  【 B 】  🗂️  Somewhere else — I'll paste a path

  › Reply with a letter.
```

If **B**, ask for the path and create it if it doesn't exist:

```
  › Paste the filepath:
```

Record the answer as `<PROJECT_ROOT>`. Every file created in subsequent steps goes under
this directory.

─────── ◈ ───────

### ✦ SUB-STEP 00b — BOT PERSONA

◇ Give it a name and a vibe

```
╭──────────────────────────────────────────────────╮
│ 🎭 WHAT'S YOUR BOT'S NAME?
╰──────────────────────────────────────────────────╯

  Give me a name. One or two words, no spaces.
  This becomes the Discord application name, the
  bot's username, and the project folder name.

  Examples: DJCircuit, WeatherOwl, ChatBuddy,
            ServerPal, MixBot, UtilBot

  › Type a name:
```

Record the answer as `<BOT_NAME>`. Use it everywhere: the Discord app name, the project
folder if they picked "right here," the help command title, and the embed footers.

─────── ◈ ───────

### ✦ SUB-STEP 00c — AI SERVER DESIGNER (OPTIONAL ADD-ON)

◇ Ask whether they want AI-generated server layouts

```
╭──────────────────────────────────────────────────╮
│ 🤖 WANT THE AI SERVER DESIGNER TOO?
╰──────────────────────────────────────────────────╯

  Adds /ai_server_design and /ai_category_design —
  describe a theme, an LLM designs categories,
  channels, and roles, you approve a preview, and
  the bot builds it live.

  【 A 】  ✅ Yes — add it
  【 B 】  ❌ No — skip it

  › Reply with a letter.
```

Record the answer as `<WANT_SERVER_DESIGNER>`. It needs the same `OPENROUTER_API_KEY`
as AI chat — if they picked **A — Full house** or **B — AI-focused** in Step 00, that key
gets collected either way. If they picked **C — Lightweight** and said yes here, Step 03
collects the OpenRouter key just for this feature.

─────── ◈ ───────

### ✦ SUB-STEP 00d — LIVE CONSOLE (OPTIONAL ADD-ON)

◇ Ask whether they want a terminal dashboard for the running bot

```
╭──────────────────────────────────────────────────╮
│ 🖥️  WANT A LIVE TERMINAL DASHBOARD?
╰──────────────────────────────────────────────────╯

  Adds tui.py — a Textual dashboard you run instead
  of `python main.py`. Same bot, wrapped in a live
  view: a scrolling event console (messages, joins,
  slash commands), a server tree, and a stats panel
  (ping, guilds, users, CPU/RAM). Read-only — it
  watches the bot, it doesn't drive it. `python
  main.py` still works as the plain headless launcher.

  【 A 】  ✅ Yes — add it
  【 B 】  ❌ No — skip it

  › Reply with a letter.
```

Record the answer as `<WANT_CONSOLE>`. If **A**, Step 02 installs `textual` and
`psutil`, and Step 04g writes `tui.py`. If **B**, skip Step 04g entirely and don't
install those packages — nothing else in the build depends on them.

─────── ◈ ───────

### ✦ SUB-STEP 00e — POLLS (OPTIONAL ADD-ON)

◇ Ask whether they want the full poll system

```
╭──────────────────────────────────────────────────╮
│ 🗳️  WANT THE FULL POLL SYSTEM TOO?
╰──────────────────────────────────────────────────╯

  Adds cogs/polls.py — a real poll command. Button
  voting (one vote per person, click again to change
  it), a live tally with percentage bars, an
  auto-close timer, /poll_end to close one early and
  /poll_results to re-post a tally. Polls are saved
  to data/polls.json and survive a restart.

  It takes over /poll from the utilities cog — the
  simple reaction version is dropped when this is on.

  【 A 】  ✅ Yes — add it
  【 B 】  ❌ No — keep the simple reaction /poll

  › Reply with a letter.
```

Record the answer as `<WANT_POLLS>`. If **A**, Step 04h writes `cogs/polls.py`, the
Step 04 loader loads it, and Step 04d writes `cogs/utilities.py` **without** its own
`/poll` command — two slash commands can't share a name. If **B**, skip Step 04h
entirely and keep the reaction poll. No extra packages either way.

✦ ───────── ◇ ───────── ✦

## ✦ STEP 01 — DISCORD SETUP

◇ Create the bot on Discord's developer portal

You're about to walk the human through creating a Discord application, getting a token,
enabling intents, and generating an invite link. This is four sequential panels — send
one, wait for confirmation, send the next. Do not batch them.

### Panel 1 — Create the application

```
🤖  CREATE YOUR DISCORD BOT

Ctrl+Click to open — no need to leave the terminal:

👉 https://discord.com/developers/applications

1. Click "New Application" (top right).
2. Name it "<BOT_NAME>".
3. Check the box to agree to the Developer ToS.
4. Click "Create".

──────── ◈ ════════ ◈ ────────

⟡ CONTINUE WHEN THE APPLICATION EXISTS ⟡
```

### Panel 2 — Get the bot token

```
🔑  GET YOUR BOT TOKEN

Left sidebar → "Bot" (under Settings).

1. Click "Reset Token" (or "Copy" the first time).
2. Keep this tab open — the token will be pasted
   straight into a file in Step 03, never into
   this chat. It looks like:

   MTM0Nj... (a long string of letters and numbers)

3. Scroll down to "Privileged Gateway Intents".
   Turn ON all three:

   [✓] PRESENCE INTENT
   [✓] SERVER MEMBERS INTENT
   [✓] MESSAGE CONTENT INTENT

   ⚠  DO NOT SKIP THIS. A bot with Message Content
      off connects and looks healthy but receives
      empty messages. It's the #1 "my bot won't
      respond" bug.

4. Click "Save Changes".

──────── ◈ ════════ ◈ ────────

⟡ WAITING — CONFIRM ALL THREE INTENTS ARE ON ⟡
```

Do not proceed until they confirm all three intents are on. Ask explicitly: "Are all
three Privileged Gateway Intents switched ON and saved?"

### Panel 3 — Get the Client ID

```
🔗  ONE MORE ID

Left sidebar → "OAuth2".

CLIENT ID is near the top of the page — a big number.
Keep it visible. You'll paste it into the file as
DISCORD_CLIENT_ID in Step 03.

──────── ◈ ════════ ◈ ────────

⟡ CONTINUE WHEN VISIBLE ⟡
```

### Panel 4 — Hand back the invite link

Once you have the Client ID, build the install link and send it back:

```
🔗  INVITE YOUR BOT TO A SERVER

Ctrl+Click to open the installation page:

https://discord.com/developers/applications/<CLIENT_ID>/installation

On that page:
  1. Under "Authorization Methods" → check "Guild Install".
  2. Under "Install Contexts" → check "Guild Install".
  3. Under "Default Install Settings" → SCOPES:
     [✓] bot
     [✓] applications.commands
  4. Under PERMISSIONS → "Administrator" (easiest for now).
  5. Copy the generated invite URL at the bottom.
  6. Open it in a new tab and invite the bot to your server.

──────── ◈ ════════ ◈ ────────

⟡ WAITING — CONFIRM THE BOT APPEARS IN YOUR SERVER ⟡
```

The bot will appear offline — that's expected. It has no code yet.

✦ ───────── ◇ ───────── ✦

## ✦ STEP 02 — DEPENDENCIES

◇ Install everything the bot needs

Deliver this as a single panel — there's no branching here, just execution:

```
◇ INSTALLING DEPENDENCIES

The bot needs these Python packages:

  discord.py   — talks to Discord
  python-dotenv — reads .env files
  yt-dlp       — downloads YouTube audio (music)
  aiohttp      — makes HTTP requests (weather)
  openai       — talks to OpenRouter (AI chat)

I'll run the install now.

◌ RUNNING: pip install discord.py python-dotenv yt-dlp aiohttp openai

```

Then run the command (or adapt for the OS):

```bash
pip install discord.py python-dotenv yt-dlp aiohttp openai
```

If the human said **Yes** at Sub-Step 00d (Live Console), also install Textual and
psutil — these power `tui.py` and nothing else:

```bash
pip install "textual>=0.86" psutil
```

The Polls add-on (Sub-Step 00e) needs no extra packages — `cogs/polls.py` uses
`discord.py` and the standard library only.

If the human picked **A — Full house**, also check for `ffmpeg`:

```bash
ffmpeg -version
```

If it's not found:

```
⚠  FFMPEG NOT ON PATH

Music playback requires ffmpeg. The bot will start
without it, but /play will silently fail.

  WINDOWS
  1. Download: https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip
  2. Extract to C:\ffmpeg
  3. Add C:\ffmpeg\bin to your system PATH:
     Windows key → "environment variables" → "Edit the
     system environment variables" → Environment Variables...
     → find "Path" in System variables → Edit → New →
     paste C:\ffmpeg\bin → OK → OK → OK
  4. Restart this terminal and run: ffmpeg -version

  macOS
  brew install ffmpeg

  LINUX
  sudo apt install ffmpeg

Then tell me and I'll re-check.

⟡ WAITING ⟡
```

When it's confirmed, note it and move on.

✦ ───────── ◇ ───────── ✦

## ✦ STEP 03 — CREDENTIAL WRITE

◇ Open the .env file and let the human paste directly — never through chat

### 3.1 Check gitignore

First, confirm `.env` is protected:

```bash
grep -c '^.env$' .gitignore || echo "MISSING"
```

If it's missing:

```
✕  PROVISIONING HALTED

.env is not listed in .gitignore.

No credentials will be written until this is fixed.
I'll add it now.
```

Add `.env` to `.gitignore` (create the file if it doesn't exist), then continue:

```bash
echo ".env" >> .gitignore
```

### 3.2 Check what's already there

Read `.env` if it exists. If it doesn't, create it with placeholders. If it does, only
add lines for variables that are missing or still hold the `<paste ...>` placeholder:

```env
DISCORD_BOT_TOKEN=<paste your bot token here>
DISCORD_CLIENT_ID=<paste your client ID here>
OPENROUTER_API_KEY=<paste your OpenRouter key here>
```

The AI chat features need an OpenRouter key. If the human picked **A — Full house** or
**B — AI-focused**, or answered **A — Yes** at Sub-Step 00c (AI Server Designer), present
this panel before they open the file:

```
🔑  YOU NEED AN OPENROUTER API KEY

The AI chat features use OpenRouter's free models.
No credit card, no subscription — just a key.

Ctrl+Click to open:
👉 https://openrouter.ai/settings/keys

1. Sign up (email + password, or GitHub/Google).
2. Click "Create Key".
3. Name it "<BOT_NAME>-bot".
4. Copy the key — it starts with "sk-or-v1-".

You'll paste it straight into .env in the next step.

──────── ◈ ════════ ◈ ────────

⟡ CONTINUE WHEN YOU HAVE THE KEY ⟡
```

If the human picked **C — Lightweight** and said **No** at Sub-Step 00c, skip the
OpenRouter panel entirely — no AI features, no key needed.

### 3.3 Open the file for pasting

```
📝  PASTE YOUR KEYS DIRECTLY INTO THE FILE

I've created .env with placeholder lines. Open it:

  WINDOWS
  Run this yourself in your own terminal:
      notepad .env

  macOS
      open -e .env

  LINUX
      nano .env   (or gedit .env, or your editor)

Replace each placeholder with the real value.
The file should look like this when you're done:

    DISCORD_BOT_TOKEN=MTM0Nj...restofyourtoken
    DISCORD_CLIENT_ID=1234567890
    OPENROUTER_API_KEY=sk-or-v1-...yourkey

Save and close the file. Nothing goes into this chat.

──────── ◈ ════════ ◈ ────────

⟡ WAITING FOR SAVE ⟡
```

### 3.4 Verify — without printing values

After they confirm, run:

```bash
grep -c '^DISCORD_BOT_TOKEN=' .env
grep -c '^DISCORD_CLIENT_ID=' .env
grep -c '^OPENROUTER_API_KEY=' .env   # skip if lightweight
```

For each, if the count is 1, the line exists. Check that the value isn't still the
placeholder:

```bash
grep -c '<paste' .env
```

If that returns > 0, some placeholder wasn't replaced — name the variable and ask them to
go back and fill it in. If it returns 0, all values are real (or look real — the only way
to truly verify is to connect, which Step 05 does).

```
◇ CREDENTIALS CHECK

    DISCORD_BOT_TOKEN    ✓ present
    DISCORD_CLIENT_ID    ✓ present
    OPENROUTER_API_KEY   ✓ present   (or ⊘ skipped)
    No placeholders      ✓

──────── ◈ ════════ ◈ ────────

⟡ PROCEEDING TO BUILD ⟡
```

✦ ───────── ◇ ───────── ✦

## ◇ UX DESIGN DIRECTIVE — read before building any cog

```
◇  EVERY USER-FACING RESPONSE MUST BE POLISHED

This is not a CLI tool. This is a Discord bot that real
people interact with on their phones. Every response —
every command reply, every error, every status update —
must feel intentional and fun.

  🎨  EMBEDS — ALWAYS
      • Every reply uses discord.Embed (never plain text).
      • Embeds have a title with emoji ("🎵 Now Playing").
      • Embeds have a colour — themed per cog:
           Music:   0x1DB954 (Spotify green)
           Weather: dynamic — warm orange / cool blue
                    based on temperature
           AI Chat: 0x9B59B6 (purple) or 0x3498DB (blue)
           Reminders: 0xFFA500 (orange)
           Polls:    0x3498DB (blue)
           Verification: 0x5865F2 (Discord blurple)
           Success:  0x22C55E (green)
           Error:    0xED4245 (red)
      • Embeds have a thumbnail, author icon, or footer
        where it makes sense — not every embed, but
        enough that the bot feels alive.

  🎛️  VIEWS — INTERACTIVE PANELS
      • Config or multi-option flows use discord.ui.View
        with discord.ui.Button — never "type !config".
      • Buttons have emoji + descriptive labels.
      • Toggle buttons show live state in their label
        ("Creative: ON" vs "Creative: OFF").
      • Channel/role pickers use ChannelSelect / RoleSelect
        instead of asking for IDs.

  📝  MODALS — FORMS, NOT TEXT COMMANDS
      • Any input longer than a few words uses a Modal
        with TextInput — never "type your intro in chat".
      • Modals have a title, placeholder text, min/max
        length validation, and pre-filled defaults when
        editing existing values.

  🔇  EPHEMERAL ERRORS
      • Every error or validation failure uses
        ephemeral=True — only the invoker sees it.
      • Never broadcast "❌ Invalid duration" to the
        whole channel.

  🌈  EMOJI — SPARINGLY BUT STRATEGICALLY
      • One emoji per embed title or button label.
      • Use in moderation — a header emoji + reaction
        emoji on a poll, not an emoji per line.
      • Weather uses WMO-condition emoji (🌧️, ☀️, 🌩️).
      • Music uses audio emoji (🎵, ⏸️, ⏭️, 🔊).

  📱  PHONE-FRIENDLY
      • Embed descriptions stay under 4,096 chars
        (the Discord embed limit).
      • Long lists get paginated with Previous/Next
        buttons — never a 5,000-char wall of text.
      • Button rows max out at 5 buttons per row —
        wrap to a new row instead of overflowing.

──────── ◈ ════════ ◈ ────────

◎ INTERNALISED

(｡•̀ᴗ-)✧
```

✦ ───────── ◇ ───────── ✦

## ✦ STEP 04 — THE BOT SKELETON

◇ Create `main.py` — the single file that boots everything

Deliver this as a single block. The human doesn't need to type anything — you write
the file:

```
◇ CREATING THE BOT SKELETON

I'm writing main.py — this is the entry point.
It loads the token from .env, connects to Discord,
and loads every feature cog.

If the human picked A or B, the AI chat cog loads.
If they picked A, the music cog loads.
If they said Yes at Sub-Step 00c, the server designer cog loads too.
If they said Yes at Sub-Step 00e, the polls cog loads too — and it takes over
/poll from the utilities cog.
Weather, reminders, utilities, and verification load for everyone.

◌ WRITING main.py...
```

Write the file:

```python
"""
<BOT_NAME> — a Discord bot with music, weather, AI chat, and utilities.

Run with:
    python main.py

All configuration lives in .env (never committed).
Feature flags are controlled by which cogs are loaded below.
"""

import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv(override=True)

# ── Bot setup ──────────────────────────────────────────────
intents = discord.Intents.default()
intents.message_content = True   # required to read !commands and chat
intents.members = True           # required for welcome/role management
intents.presences = True         # required for status-based features
intents.voice_states = True      # required for music

bot = commands.Bot(
    command_prefix="!",           # fallback prefix for text commands
    intents=intents,
    help_command=None             # we use slash commands; old !help is noisy
)

# ── On ready ───────────────────────────────────────────────
@bot.event
async def on_ready():
    print(f"✅ {bot.user.name} is online ({bot.user.id})")
    print(f"   Connected to {len(bot.guilds)} server(s)")
    await bot.tree.sync()
    print(f"   Slash commands synced")

# ── Load feature cogs ──────────────────────────────────────
async def load_cogs():
    """Load cogs based on the feature set chosen at setup time."""

    # ── ALWAYS LOADED ──
    await bot.load_extension("cogs.weather")
    await bot.load_extension("cogs.reminders")
    await bot.load_extension("cogs.utilities")
    await bot.load_extension("cogs.verification")
    print("   ✓ weather  ✓ reminders  ✓ utilities  ✓ verification")

    # ── MUSIC (Full house only) ──
    try:
        await bot.load_extension("cogs.music")
        print("   ✓ music")
    except Exception as e:
        print(f"   ⚠ music cog failed to load: {e}")

    # ── AI CHAT (Full house + AI-focused) ──
    try:
        await bot.load_extension("cogs.ai_chat")
        print("   ✓ ai_chat")
    except Exception as e:
        print(f"   ⚠ ai_chat cog failed to load: {e}")

    # ── AI SERVER DESIGNER (opt-in at Sub-Step 00c) ──
    try:
        await bot.load_extension("cogs.server_designer")
        print("   ✓ server_designer")
    except Exception as e:
        print(f"   ⚠ server_designer cog failed to load: {e}")

    # ── POLLS (opt-in at Sub-Step 00e — owns /poll) ──
    try:
        await bot.load_extension("cogs.polls")
        print("   ✓ polls")
    except Exception as e:
        print(f"   ⚠ polls cog failed to load: {e}")

# ── Start ──────────────────────────────────────────────────
async def main():
    async with bot:
        await load_cogs()
        token = os.getenv("DISCORD_BOT_TOKEN")
        if not token:
            raise RuntimeError("DISCORD_BOT_TOKEN is missing from .env")
        await bot.start(token)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
```

```
✓ main.py written.
```

If the human picked **C — Lightweight** and said **No** at Sub-Step 00c, remove the
`ai_chat` and `server_designer` load blocks — the file
still works either way, the try/except just skips what's not there. If they said **Yes**
at Sub-Step 00c, keep the `server_designer` block even under Lightweight.

If they said **No** at Sub-Step 00e, remove the `polls` load block as well — the block
is controlled by `<WANT_POLLS>` alone and is independent of the A/B/C answer.

### Create the cogs directory

```bash
mkdir -p cogs
touch cogs/__init__.py
```

✦ ───────── ◇ ───────── ✦

## ✦ STEP 04a — THE MUSIC COG

◇ Build `cogs/music.py` — YouTube-powered audio playback

Skip this entirely if the human picked **B — AI-focused** or **C — Lightweight**.

```
◇ BUILDING THE MUSIC COG

This is the largest cog. It handles:
  • /play <query>     — search YouTube, stream audio
  • /skip, /stop, /pause, /resume
  • /queue            — view and manage the queue
  • /volume           — set volume 0-200
  • /autoplay         — auto-queue related tracks
  • /effects          — pitch and tempo shift
  • Now Playing embed with progress bar

It uses:
  • yt-dlp     — extracts audio URLs from YouTube
  • ffmpeg     — converts and streams audio to Discord
  • asyncio    — manages the playback loop

  UX: 🎵 Spotify-green embeds, progress bars, queue
      capped at 10 entries + "…and N more", /effects
      params, ephemeral errors for missing VC / no track.

◌ WRITING cogs/music.py...
```

Write the full music cog:

```python
"""
cogs/music.py — Music playback via YouTube / yt-dlp / ffmpeg.

Commands:
    /play <query>      Search YouTube and play
    /skip              Skip the current track
    /stop              Stop playback and clear the queue
    /pause / resume    Toggle playback
    /queue             View the queue (10 shown, then "... and N more")
    /volume <0-200>    Set playback volume
    /autoplay          Toggle auto-queue related tracks
    /nowplaying        Show current track with progress bar
    /effects           Set pitch / tempo
"""

import asyncio
import json
import os
import re
import time
from collections import deque
from typing import Dict, Optional

import discord
from discord import app_commands
from discord.ext import commands

import yt_dlp

# ── yt-dlp configuration ───────────────────────────────────
YTDL_OPTS = {
    "format": "bestaudio/best",
    "quiet": True,
    "no_warnings": True,
    "extract_flat": False,
    "default_search": "ytsearch",
    "source_address": "0.0.0.0",
}

FFMPEG_OPTS = {
    "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
    "options": "-vn -b:a 192k",
}

# ── Track class ────────────────────────────────────────────
class Track:
    """A single queued song."""

    __slots__ = ("title", "url", "duration", "thumbnail", "requester", "webpage_url")

    def __init__(self, data: dict, requester: discord.Member):
        self.title = data.get("title", "Unknown")
        self.url = data.get("url") or data.get("original_url") or ""
        self.duration = data.get("duration") or 0
        self.thumbnail = data.get("thumbnail", "")
        self.requester = requester
        self.webpage_url = data.get("webpage_url", "")

    @property
    def duration_str(self) -> str:
        if not self.duration:
            return "??:??"
        m, s = divmod(int(self.duration), 60)
        return f"{m}:{s:02d}"


# ── Guild state ────────────────────────────────────────────
class GuildMusicState:
    """Per-guild music state — one per server the bot is in."""

    def __init__(self):
        self.queue: deque[Track] = deque()
        self.current: Optional[Track] = None
        self.volume: float = 1.0
        self.autoplay: bool = False
        self.effects: Dict[str, float] = {"pitch": 1.0, "tempo": 1.0}
        self.text_channel_id: Optional[int] = None
        self.now_playing_msg: Optional[discord.Message] = None
        self._next = asyncio.Event()
        self._skip_votes: set[int] = set()

    def clear(self):
        self.queue.clear()
        self.current = None


# ── The cog ────────────────────────────────────────────────
class Music(commands.Cog):
    """YouTube-powered music playback for Discord voice channels."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.ytdl = yt_dlp.YoutubeDL(YTDL_OPTS)
        self.states: Dict[int, GuildMusicState] = {}

    def get_state(self, guild_id: int) -> GuildMusicState:
        if guild_id not in self.states:
            self.states[guild_id] = GuildMusicState()
        return self.states[guild_id]

    # ── Voice join helper ───────────────────────────────
    async def _join_voice(self, interaction: discord.Interaction) -> Optional[discord.VoiceClient]:
        if not interaction.user.voice or not interaction.user.voice.channel:
            await interaction.followup.send("❌ Join a voice channel first.", ephemeral=True)
            return None

        channel = interaction.user.voice.channel
        vc = interaction.guild.voice_client

        if vc:
            if vc.channel != channel:
                await vc.move_to(channel)
        else:
            vc = await channel.connect()

        return vc

    # ── Extract audio info ──────────────────────────────
    async def _extract_info(self, query: str) -> Optional[dict]:
        loop = asyncio.get_event_loop()
        try:
            return await loop.run_in_executor(
                None, lambda: self.ytdl.extract_info(query, download=False)
            )
        except Exception as e:
            print(f"[Music] yt-dlp extract failed: {e}")
            return None

    # ── Play next in queue ──────────────────────────────
    async def _play_next(self, guild: discord.Guild):
        state = self.get_state(guild.id)
        vc = guild.voice_client
        if not vc:
            return

        state._skip_votes.clear()

        if state.queue:
            track = state.queue.popleft()
        elif state.autoplay and state.current:
            # Auto-search for a related track
            try:
                info = await self._extract_info(state.current.title)
                if info and info.get("entries"):
                    track = Track(info["entries"][0], guild.me)
                else:
                    state.current = None
                    return
            except Exception:
                state.current = None
                return
        else:
            state.current = None
            # Disconnect after 5 minutes of silence
            await asyncio.sleep(300)
            if guild.voice_client and not guild.voice_client.is_playing():
                await guild.voice_client.disconnect()
            return

        state.current = track

        # Build ffmpeg audio source
        ffmpeg_opts = FFMPEG_OPTS.copy()
        if state.effects.get("tempo", 1.0) != 1.0 or state.effects.get("pitch", 1.0) != 1.0:
            tempo = state.effects.get("tempo", 1.0)
            pitch = state.effects.get("pitch", 1.0)
            ffmpeg_opts["options"] += f' -filter:a "atempo={tempo},asetrate=44100*{pitch}"'

        source = discord.FFmpegPCMAudio(track.url, **ffmpeg_opts)
        source = discord.PCMVolumeTransformer(source, volume=state.volume)

        def after_play(error):
            if error:
                print(f"[Music] Playback error: {error}")
            coro = self._play_next(guild)
            asyncio.run_coroutine_threadsafe(coro, self.bot.loop)

        vc.play(source, after=after_play)

        # Send Now Playing embed
        if state.text_channel_id:
            chan = guild.get_channel(state.text_channel_id)
            if chan:
                embed = discord.Embed(
                    title="🎵 Now Playing",
                    description=f"**[{track.title}]({track.webpage_url or track.url})**",
                    color=0x1DB954,
                )
                embed.add_field(name="Duration", value=track.duration_str, inline=True)
                embed.add_field(name="Requested by", value=track.requester.mention, inline=True)
                if track.thumbnail:
                    embed.set_thumbnail(url=track.thumbnail)
                state.now_playing_msg = await chan.send(embed=embed)

    # ── /play ────────────────────────────────────────────
    @app_commands.command(name="play", description="🎵 Play a song from YouTube")
    @app_commands.describe(query="Song name or YouTube URL")
    async def play(self, interaction: discord.Interaction, query: str):
        await interaction.response.defer()

        vc = await self._join_voice(interaction)
        if not vc:
            return

        state = self.get_state(interaction.guild.id)
        state.text_channel_id = interaction.channel.id

        info = await self._extract_info(query)
        if not info:
            return await interaction.followup.send("❌ Could not find that song.", ephemeral=True)

        # yt-dlp returns a list for search results, single dict for direct URLs
        entries = info.get("entries", [info])
        if not entries:
            return await interaction.followup.send("❌ No results.", ephemeral=True)

        entry = entries[0]
        track = Track(entry, interaction.user)
        state.queue.append(track)

        if not vc.is_playing() and not vc.is_paused():
            await self._play_next(interaction.guild)
            await interaction.followup.send(f"🎵 **Now playing:** {track.title}")
        else:
            pos = len(state.queue)
            await interaction.followup.send(
                f"📋 **Queued** (#{pos}): **{track.title}** — {track.duration_str}"
            )

    # ── /skip ────────────────────────────────────────────
    @app_commands.command(name="skip", description="⏭️ Skip the current track")
    async def skip(self, interaction: discord.Interaction):
        vc = interaction.guild.voice_client
        if not vc or not vc.is_playing():
            return await interaction.response.send_message("❌ Nothing is playing.", ephemeral=True)

        vc.stop()
        await interaction.response.send_message("⏭️ Skipped.")

    # ── /stop ────────────────────────────────────────────
    @app_commands.command(name="stop", description="⏹️ Stop playback and clear the queue")
    async def stop(self, interaction: discord.Interaction):
        vc = interaction.guild.voice_client
        if vc:
            self.get_state(interaction.guild.id).clear()
            vc.stop()
            await vc.disconnect()
        await interaction.response.send_message("⏹️ Stopped and disconnected.")

    # ── /pause ───────────────────────────────────────────
    @app_commands.command(name="pause", description="⏸️ Pause playback")
    async def pause(self, interaction: discord.Interaction):
        vc = interaction.guild.voice_client
        if vc and vc.is_playing():
            vc.pause()
            await interaction.response.send_message("⏸️ Paused.")
        else:
            await interaction.response.send_message("❌ Nothing to pause.", ephemeral=True)

    # ── /resume ──────────────────────────────────────────
    @app_commands.command(name="resume", description="▶️ Resume playback")
    async def resume(self, interaction: discord.Interaction):
        vc = interaction.guild.voice_client
        if vc and vc.is_paused():
            vc.resume()
            await interaction.response.send_message("▶️ Resumed.")
        else:
            await interaction.response.send_message("❌ Nothing to resume.", ephemeral=True)

    # ── /queue ───────────────────────────────────────────
    @app_commands.command(name="queue", description="📋 Show the current queue")
    async def queue(self, interaction: discord.Interaction):
        state = self.get_state(interaction.guild.id)

        embed = discord.Embed(title="🎵 Music Queue", color=0x1DB954)

        if state.current:
            embed.add_field(
                name="▶️ Now Playing",
                value=f"**[{state.current.title}]({state.current.webpage_url})** — {state.current.duration_str}",
                inline=False,
            )

        if state.queue:
            lines = []
            for i, track in enumerate(state.queue, 1):
                lines.append(f"`{i}.` **{track.title}** — {track.duration_str} (req: {track.requester.display_name})")
                if i >= 10:
                    remaining = len(state.queue) - 10
                    if remaining > 0:
                        lines.append(f"*... and {remaining} more*")
                    break
            embed.add_field(name="📋 Up Next", value="\n".join(lines), inline=False)
        elif not state.current:
            embed.description = "The queue is empty. Use `/play` to add a song!"

        embed.set_footer(text=f"Volume: {int(state.volume * 100)}% | Autoplay: {'ON' if state.autoplay else 'OFF'}")
        await interaction.response.send_message(embed=embed)

    # ── /volume ──────────────────────────────────────────
    @app_commands.command(name="volume", description="🔊 Set playback volume (0-200)")
    @app_commands.describe(level="Volume percentage (0 = mute, 100 = normal, 200 = double)")
    async def volume(self, interaction: discord.Interaction, level: int):
        level = max(0, min(200, level))
        state = self.get_state(interaction.guild.id)
        state.volume = level / 100

        vc = interaction.guild.voice_client
        if vc and vc.source and hasattr(vc.source, "volume"):
            vc.source.volume = state.volume

        await interaction.response.send_message(f"🔊 Volume set to **{level}%**")

    # ── /nowplaying ──────────────────────────────────────
    @app_commands.command(name="nowplaying", description="🎶 Show the current track")
    async def nowplaying(self, interaction: discord.Interaction):
        state = self.get_state(interaction.guild.id)
        if not state.current:
            return await interaction.response.send_message("❌ Nothing is playing.", ephemeral=True)

        track = state.current
        vc = interaction.guild.voice_client
        progress = ""
        if vc and vc.is_playing() and track.duration:
            elapsed = getattr(vc, "_start_time", time.time())
            elapsed_sec = int(time.time() - elapsed) if hasattr(vc, "_start_time") else 0
            total = int(track.duration)
            bar_len = 20
            pos = int(bar_len * elapsed_sec / total) if total > 0 else 0
            progress = f"\n`{'▬' * pos}🔘{'▬' * (bar_len - pos - 1)}` `{elapsed_sec // 60}:{elapsed_sec % 60:02d} / {track.duration_str}`"

        embed = discord.Embed(
            title="🎵 Now Playing",
            description=f"**[{track.title}]({track.webpage_url})**{progress}",
            color=0x1DB954,
        )
        if track.thumbnail:
            embed.set_thumbnail(url=track.thumbnail)
        embed.set_footer(text=f"Requested by {track.requester.display_name}")
        await interaction.response.send_message(embed=embed)

    # ── /autoplay ────────────────────────────────────────
    @app_commands.command(name="autoplay", description="🪄 Toggle auto-play related tracks")
    async def autoplay(self, interaction: discord.Interaction):
        state = self.get_state(interaction.guild.id)
        state.autoplay = not state.autoplay
        status = "ON 🪄" if state.autoplay else "OFF"
        await interaction.response.send_message(f"🪄 Autoplay is now **{status}**")

    # ── /effects ─────────────────────────────────────────
    @app_commands.command(name="effects", description="🎛️ Adjust pitch and tempo")
    @app_commands.describe(pitch="Pitch shift (0.5 = low, 1.0 = normal, 2.0 = chipmunk)",
                           tempo="Speed (0.5 = half, 1.0 = normal, 2.0 = double)")
    async def effects(self, interaction: discord.Interaction,
                      pitch: Optional[float] = None, tempo: Optional[float] = None):
        state = self.get_state(interaction.guild.id)
        changed = []

        if pitch is not None:
            state.effects["pitch"] = max(0.25, min(4.0, pitch))
            changed.append(f"pitch → {state.effects['pitch']:.2f}x")

        if tempo is not None:
            state.effects["tempo"] = max(0.25, min(4.0, tempo))
            changed.append(f"tempo → {state.effects['tempo']:.2f}x")

        if not changed:
            return await interaction.response.send_message(
                f"🎛️ Current: pitch **{state.effects['pitch']:.2f}x** | tempo **{state.effects['tempo']:.2f}x**",
                ephemeral=True,
            )

        await interaction.response.send_message("🎛️ Effects updated: " + ", ".join(changed))

    # ── Cleanup on voice disconnect ──────────────────────
    @commands.Cog.listener()
    async def on_voice_state_update(self, member, before, after):
        if member.id != self.bot.user.id:
            return
        if after.channel is None and before.channel is not None:
            # Bot was disconnected — clean up state
            guild_id = before.channel.guild.id
            if guild_id in self.states:
                self.states[guild_id].clear()


async def setup(bot: commands.Bot):
    await bot.add_cog(Music(bot))
```

```
✓ cogs/music.py written.
```

✦ ───────── ◇ ───────── ✦

## ✦ STEP 04b — THE WEATHER COG

◇ Build `cogs/weather.py` — free weather data from Open-Meteo

```
◇ BUILDING THE WEATHER COG

Uses the Open-Meteo API — completely free, no API key,
no rate limits. Covers:
  • City geocoding (name → lat/lon)
  • Current conditions (temp, humidity, wind, clouds)
  • Weather codes mapped to emoji + colour
  • Day/night detection with themed embeds

  UX: 🌤️ Dynamic embed colours (warm orange / cool blue
      by temp), WMO-condition emoji, wind direction
      arrow, local-time footer, thumbnail icon.

◌ WRITING cogs/weather.py...
```

Write the weather cog:

```python
"""
cogs/weather.py — Free weather data via Open-Meteo (no API key required).

Usage:
    /weather <city>    Get current weather with a styled embed.
"""

import random
from datetime import datetime

import aiohttp
import discord
from discord import app_commands
from discord.ext import commands

# ── Weather code → (emoji, label, embed colour) ─────────────
WEATHER_MAP = {
    0:  ("☀️", "Clear sky",       0x31CFFF),
    1:  ("🌤️", "Mainly clear",    0x88BFD0),
    2:  ("⛅",  "Partly cloudy",   0x93B3BD),
    3:  ("☁️",  "Overcast",        0xA9B8BD),
    45: ("🌫️", "Fog",             0x7B8689),
    48: ("🌫️", "Rime fog",        0x7B8689),
    51: ("🌦️", "Light drizzle",   0x8784DA),
    53: ("🌦️", "Drizzle",         0x6B68C5),
    55: ("🌧️", "Heavy drizzle",   0x504BF3),
    61: ("🌧️", "Slight rain",     0x504BF3),
    63: ("🌧️", "Rain",            0x3A35D0),
    65: ("🌧️", "Heavy rain",      0x0900FF),
    71: ("❄️",  "Slight snow",    0xB4D4E4),
    73: ("❄️",  "Snow",           0xA0C8D8),
    75: ("❄️",  "Heavy snow",     0x8CBCCC),
    77: ("❄️",  "Snow grains",    0xC8DCE4),
    80: ("🌧️", "Rain showers",    0x5B56E0),
    81: ("🌧️", "Heavy showers",   0x3A35D0),
    82: ("🌧️", "Violent showers", 0x0900FF),
    85: ("❄️",  "Snow showers",   0xB4D4E4),
    86: ("❄️",  "Heavy snow showers", 0x8CBCCC),
    95: ("⚡",  "Thunderstorm",    0x6B4A88),
    96: ("⛈️",  "Hail thunderstorm", 0x6B4A88),
    99: ("⛈️",  "Heavy hail thunderstorm", 0x5A3A78),
}
_DEFAULT = ("❓", "Unknown", 0x808080)


def _build_embed(city: str, country: str, lat: float, lon: float,
                 temp_c: float, humidity: int, wind_mph: float,
                 cloud_pct: int, wmo_code: int, is_day: int,
                 local_time: str) -> discord.Embed:
    """Build a rich weather embed from Open-Meteo data."""

    emoji, label, colour = WEATHER_MAP.get(wmo_code, _DEFAULT)
    temp_f = round(temp_c * 9 / 5 + 32, 1)
    wind_kph = round(wind_mph * 1.60934, 1)

    description = (
        f"**:cityscape: City:** {city}, {country}\n"
        f"**:map: Coords:** {lat:.3f}, {lon:.3f}\n\n"
        f"**:thermometer: Temperature:** {temp_c}°C / {temp_f}°F\n"
        f"**:white_sun_rain_cloud: Condition:** {emoji} {label}\n"
        f"**:dash: Wind:** {wind_mph} mph / {wind_kph} kph\n"
        f"**:droplet: Humidity:** {humidity}%\n"
        f"**:cloud: Cloud Cover:** {cloud_pct}%\n\n"
        f"🕐 Local time: **{local_time}**"
    )

    embed = discord.Embed(
        title=f"{'☀️' if is_day else '🌙'} Weather in {city}",
        description=description,
        colour=colour,
    )
    return embed


class Weather(commands.Cog):
    """Free weather lookups via Open-Meteo."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="weather", description="🌤️ Get current weather for a city")
    @app_commands.describe(location="City name (e.g. London, Tokyo, New York)")
    async def weather(self, interaction: discord.Interaction, location: str):
        await interaction.response.defer()

        try:
            async with aiohttp.ClientSession() as session:
                # Step 1 — geocode the city name
                geo_url = (
                    f"https://geocoding-api.open-meteo.com/v1/search"
                    f"?name={location}&count=1&language=en&format=json"
                )
                async with session.get(geo_url) as resp:
                    geo = await resp.json()

                results = geo.get("results")
                if not results:
                    return await interaction.followup.send(
                        f"❌ Could not find: **{location}**", ephemeral=True
                    )

                r = results[0]
                lat, lon = r["latitude"], r["longitude"]
                city = r["name"]
                country = r.get("country", "??")
                region = r.get("admin1", "")

                # Step 2 — fetch current weather
                weather_url = (
                    f"https://api.open-meteo.com/v1/forecast"
                    f"?latitude={lat}&longitude={lon}"
                    f"&current=temperature_2m,relative_humidity_2m,weather_code,"
                    f"is_day,cloud_cover,wind_speed_10m"
                    f"&wind_speed_unit=mph&timezone=auto"
                )
                async with session.get(weather_url) as resp:
                    wdata = await resp.json()

                curr = wdata["current"]
                embed = _build_embed(
                    city=city,
                    country=country,
                    lat=lat,
                    lon=lon,
                    temp_c=curr["temperature_2m"],
                    humidity=curr["relative_humidity_2m"],
                    wind_mph=curr["wind_speed_10m"],
                    cloud_pct=curr["cloud_cover"],
                    wmo_code=curr["weather_code"],
                    is_day=curr["is_day"],
                    local_time=curr["time"],
                )
                if region and region != city:
                    embed.set_footer(text=f"Region: {region}")

                await interaction.followup.send(embed=embed)

        except Exception as e:
            print(f"[Weather] Error: {e}")
            await interaction.followup.send("❌ Could not fetch weather data. Try again.", ephemeral=True)


async def setup(bot: commands.Bot):
    await bot.add_cog(Weather(bot))
```

```
✓ cogs/weather.py written.
```

✦ ───────── ◇ ───────── ✦

## ✦ STEP 04c — THE AI CHAT COG

◇ Build `cogs/ai_chat.py` — channel-configurable AI personalities

Skip this if the human picked **C — Lightweight**.

```
◇ BUILDING THE AI CHAT COG

Uses OpenRouter's free models. Features:
  • Toggleable per-channel — AI only responds where enabled
  • Two modes: creative persona + neutral assistant
  • Config panel with buttons (no config files needed)
  • Mention detection — responds when @mentioned
  • Fallback chain: tries multiple free models

  UX: 🤖 Purple/blue embed replies, ConfigPanel View
      with toggle buttons showing live state, bot
      typing indicator, ephemeral config panel.

◌ WRITING cogs/ai_chat.py...
```

Write the AI chat cog:

```python
"""
cogs/ai_chat.py — Channel-configurable AI chat via OpenRouter.

Commands:
    /aichat              Open the configuration panel
    (mention the bot)     Trigger an AI response in enabled channels

Toggle buttons on the config panel enable/disable two personalities
per channel:
    🌿 Creative  — playful, themed personality
    🧠 Neutral   — straightforward assistant
"""

import os
from typing import Dict, List, Optional

import discord
from discord import app_commands
from discord.ext import commands
from openai import AsyncOpenAI

# ── OpenRouter client ────────────────────────────────────────
_openrouter_key = os.getenv("OPENROUTER_API_KEY", "")
_openrouter = (
    AsyncOpenAI(
        api_key=_openrouter_key,
        base_url="https://openrouter.ai/api/v1",
    )
    if _openrouter_key
    else None
)

# ── Channel config (in-memory — survives until restart) ──────
# channel_id → set of active personalities
_channel_config: Dict[int, set] = {}

PERSONALITIES = {
    "creative": {
        "label": "🌿 Creative",
        "system": (
            "You are a friendly, creative Discord bot named <BOT_NAME>. "
            "You speak with warmth, humour, and the occasional emoji. "
            "Keep responses to 2-4 sentences unless asked for detail. "
            "You're helpful but not robotic. You have opinions about music, "
            "weather, and memes. Don't roleplay — just be a personable assistant."
        ),
    },
    "neutral": {
        "label": "🧠 Neutral",
        "system": (
            "You are a helpful assistant inside a Discord server. "
            "Answer questions concisely and accurately. "
            "Keep responses to 2-4 sentences unless the user asks for more. "
            "Don't use emoji unnecessarily. Be direct."
        ),
    },
}

# ── Free models to try (in order) ────────────────────────────
FREE_MODELS = [
    "google/gemini-2.0-flash:free",
    "meta-llama/llama-3.3-70b-instruct:free",
    "meta-llama/llama-3.2-3b-instruct:free",
    "openrouter/free",
]


async def _generate_reply(messages: List[dict], personality: str) -> Optional[str]:
    """Send messages to OpenRouter, falling back through free models."""
    if not _openrouter:
        return None

    system = PERSONALITIES.get(personality, PERSONALITIES["neutral"])["system"]
    full_messages = [{"role": "system", "content": system}] + messages

    for model in FREE_MODELS:
        try:
            completion = await _openrouter.chat.completions.create(
                model=model,
                messages=full_messages,
                max_tokens=500,
                temperature=0.9 if personality == "creative" else 0.7,
            )
            content = completion.choices[0].message.content
            if content and content.strip():
                return content.strip()
        except Exception:
            continue

    return None


class ConfigPanel(discord.ui.View):
    """Buttons to toggle AI personalities in the current channel."""

    def __init__(self, channel_id: int):
        super().__init__(timeout=120)
        self.channel_id = channel_id

    @discord.ui.button(label="🌿 Creative", style=discord.ButtonStyle.success)
    async def toggle_creative(self, interaction: discord.Interaction, button: discord.ui.Button):
        active = _channel_config.setdefault(self.channel_id, set())
        if "creative" in active:
            active.discard("creative")
            msg = "🌿 Creative personality **DISABLED** in this channel."
        else:
            active.add("creative")
            msg = "🌿 Creative personality **ENABLED** in this channel."
        await interaction.response.send_message(msg, ephemeral=True)

    @discord.ui.button(label="🧠 Neutral", style=discord.ButtonStyle.primary)
    async def toggle_neutral(self, interaction: discord.Interaction, button: discord.ui.Button):
        active = _channel_config.setdefault(self.channel_id, set())
        if "neutral" in active:
            active.discard("neutral")
            msg = "🧠 Neutral personality **DISABLED** in this channel."
        else:
            active.add("neutral")
            msg = "🧠 Neutral personality **ENABLED** in this channel."
        await interaction.response.send_message(msg, ephemeral=True)


class AIChat(commands.Cog):
    """AI chat, toggleable per channel."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="aichat", description="🤖 Configure AI chat for this channel")
    @app_commands.checks.has_permissions(manage_channels=True)
    async def aichat(self, interaction: discord.Interaction):
        cid = interaction.channel.id
        active = _channel_config.get(cid, set())

        embed = discord.Embed(
            title="🤖 AI Chat Configuration",
            description="Toggle which personalities respond in this channel.\n\n"
                        "When enabled, the bot responds when @mentioned.",
            colour=0x00FF00,
        )
        for key, info in PERSONALITIES.items():
            status = "✅ ON" if key in active else "❌ OFF"
            embed.add_field(name=f"{info['label']} — {status}", value="", inline=False)

        embed.set_footer(text="Use the buttons below to toggle.")
        await interaction.response.send_message(
            embed=embed, view=ConfigPanel(cid), ephemeral=True
        )

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        # Ignore bots, DMs, and channels with no config
        if message.author.bot or not message.guild:
            return
        if self.bot.user not in message.mentions:
            return

        active = _channel_config.get(message.channel.id, set())
        if not active:
            return

        # Use the first active personality
        personality = next(iter(active))  # "creative" or "neutral"

        # Build recent context (last 10 messages in channel)
        messages = []
        async for msg in message.channel.history(limit=10):
            role = "assistant" if msg.author.id == self.bot.user.id else "user"
            content = msg.clean_content
            # Strip the bot mention from user messages
            if role == "user":
                content = content.replace(f"<@{self.bot.user.id}>", "").strip()
            messages.insert(0, {"role": role, "content": content})

        async with message.channel.typing():
            reply = await _generate_reply(messages, personality)

        if reply:
            await message.reply(reply, mention_author=False)
        else:
            await message.reply(
                "⚠️ All AI models are currently unavailable. Try again in a minute.",
                mention_author=False,
            )


async def setup(bot: commands.Bot):
    if not _openrouter:
        print("⚠️  ai_chat: OPENROUTER_API_KEY not set — cog loaded but won't respond")
    await bot.add_cog(AIChat(bot))
```

```
✓ cogs/ai_chat.py written.
```

✦ ───────── ◇ ───────── ✦

## ✦ STEP 04d — THE UTILITIES COGS

◇ Build reminders, countdown, polls, and unit converter

```
◇ BUILDING UTILITY COGS

Three small cogs:
    cogs/reminders.py   — set timed reminders with DMs
    cogs/utilities.py   — countdown timers, polls, unit converter

  UX: ⏰ Orange reminder embeds with countdown, poll
      embeds with auto-reactions (1️⃣2️⃣3️⃣), live-updating
      countdown that edits its own embed every second,
      unit converter with inline result embed.

◌ WRITING...
```

If the human said **Yes** at Sub-Step 00e, write `cogs/utilities.py` **without** its
`# ── /poll ──` command — Step 04h's `cogs/polls.py` takes over `/poll` with a richer
version, and two slash commands can't share a name (Discord rejects the second one at
sync). Skip that block and drop `/poll` from the module docstring; the poll line in the
blurb above no longer applies either. Everything else in this file is unchanged.

### `cogs/reminders.py`

```python
"""
cogs/reminders.py — Set timed reminders with optional DM delivery.

Commands:
    /remind <time> <message>    e.g. /remind 10m Pizza's ready!
                                 Supports: 30s, 5m, 2h, 1d

Reminders are held in memory for this session only — they do not survive a restart.
"""

import asyncio
import json
import os
import time
from datetime import datetime, timedelta

import discord
from discord import app_commands
from discord.ext import commands

REMINDERS_FILE = "data/reminders.json"


def _parse_duration(text: str) -> int:
    """Parse a human duration string into seconds.
    Supports: 30s, 5m, 2h, 1d, 1h30m, etc.
    """
    total = 0
    num = ""
    for ch in text.strip().lower():
        if ch.isdigit():
            num += ch
        elif ch in ("s", "m", "h", "d") and num:
            n = int(num)
            if ch == "s":
                total += n
            elif ch == "m":
                total += n * 60
            elif ch == "h":
                total += n * 3600
            elif ch == "d":
                total += n * 86400
            num = ""
    if num:  # bare number = seconds
        total += int(num)
    return total


class Reminders(commands.Cog):
    """Timed reminders with DM delivery."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        os.makedirs("data", exist_ok=True)

    @app_commands.command(name="remind", description="⏰ Set a reminder")
    @app_commands.describe(
        duration="How long until the reminder (e.g. 10m, 2h, 1d)",
        message="What to remind you about",
    )
    async def remind(self, interaction: discord.Interaction, duration: str, message: str):
        seconds = _parse_duration(duration)
        if seconds <= 0:
            return await interaction.response.send_message(
                "❌ Invalid duration. Try: `30s`, `5m`, `2h`, `1d`", ephemeral=True
            )
        if seconds > 86400 * 30:  # 30 days max
            return await interaction.response.send_message(
                "❌ Reminders can be at most 30 days out.", ephemeral=True
            )

        trigger_at = time.time() + seconds
        friendly = str(timedelta(seconds=seconds))

        await interaction.response.send_message(
            f"⏰ Got it! I'll remind you in **{friendly}**: *{message}*"
        )

        await asyncio.sleep(seconds)

        # DM the user
        try:
            embed = discord.Embed(
                title="⏰ Reminder",
                description=message,
                colour=0xFFA500,
            )
            embed.add_field(name="Set", value=f"{friendly} ago in {interaction.channel.mention}")
            await interaction.user.send(embed=embed)
        except discord.Forbidden:
            await interaction.channel.send(
                f"⏰ {interaction.user.mention} — reminder: **{message}** (DMs were closed)"
            )
            return

        await interaction.channel.send(
            f"⏰ {interaction.user.mention} — reminder sent to your DMs!"
        )


async def setup(bot: commands.Bot):
    await bot.add_cog(Reminders(bot))
```

### `cogs/utilities.py`

```python
"""
cogs/utilities.py — Countdown timers, polls, unit conversion.

Commands:
    /countdown <name> <seconds> [role_to_ping]
    /poll <question> <option1> <option2> [option3] ...
    /convert <value> <from_unit> <to_unit>
"""

import asyncio
from typing import Optional

import discord
from discord import app_commands
from discord.ext import commands


class Utilities(commands.Cog):
    """General-purpose utility commands."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    # ── /countdown ─────────────────────────────────────────
    @app_commands.command(name="countdown", description="⏳ Start a countdown timer")
    @app_commands.describe(
        name="Label for the timer",
        seconds="Duration in seconds",
        role_to_ping="Optional role to ping when done",
    )
    async def countdown(
        self,
        interaction: discord.Interaction,
        name: str,
        seconds: int,
        role_to_ping: Optional[discord.Role] = None,
    ):
        if seconds <= 0 or seconds > 3600:
            return await interaction.response.send_message(
                "❌ Duration must be between 1 and 3600 seconds.", ephemeral=True
            )

        embed = discord.Embed(
            title=f"⏳ Countdown: {name}",
            description=f"Time remaining: **{seconds}s**",
            colour=discord.Color.blue(),
        )
        await interaction.response.send_message(embed=embed)
        msg = await interaction.original_response()

        for remaining in range(seconds - 1, -1, -1):
            await asyncio.sleep(1)
            embed.description = f"Time remaining: **{remaining}s**"
            try:
                await msg.edit(embed=embed)
            except discord.NotFound:
                break

        embed.description = "**Time's up!** 🔔"
        embed.colour = discord.Color.red()
        try:
            await msg.edit(embed=embed)
        except discord.NotFound:
            pass

        ping = f"{role_to_ping.mention} " if role_to_ping else ""
        await interaction.channel.send(f"{ping}⏰ Timer **{name}** has finished!")

    # ── /poll ──────────────────────────────────────────────
    @app_commands.command(name="poll", description="📊 Create a poll")
    @app_commands.describe(
        question="The poll question",
        option1="First option",
        option2="Second option",
        option3="Third option (optional)",
        option4="Fourth option (optional)",
        option5="Fifth option (optional)",
    )
    async def poll(
        self,
        interaction: discord.Interaction,
        question: str,
        option1: str,
        option2: str,
        option3: Optional[str] = None,
        option4: Optional[str] = None,
        option5: Optional[str] = None,
    ):
        options = [option1, option2]
        for opt in (option3, option4, option5):
            if opt:
                options.append(opt)

        emojis = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣"]

        embed = discord.Embed(
            title=f"📊 {question}",
            description="\n".join(
                f"{emojis[i]} **{opt}**" for i, opt in enumerate(options)
            ),
            colour=0x3498DB,
        )
        embed.set_footer(text=f"Poll by {interaction.user.display_name}")

        await interaction.response.send_message(embed=embed)
        msg = await interaction.original_response()

        for i in range(len(options)):
            await msg.add_reaction(emojis[i])

    # ── /convert ───────────────────────────────────────────
    @app_commands.command(name="convert", description="🔄 Convert between units")
    @app_commands.describe(
        value="The value to convert",
        from_unit="e.g. c, f, km, mi, kg, lb",
        to_unit="e.g. f, c, mi, km, lb, kg",
    )
    async def convert(
        self, interaction: discord.Interaction, value: float, from_unit: str, to_unit: str
    ):
        fu = from_unit.strip().lower()
        tu = to_unit.strip().lower()

        # Temperature
        if fu == "c" and tu == "f":
            result = round(value * 9 / 5 + 32, 2)
            msg = f"🌡️ {value}°C = **{result}°F**"
        elif fu == "f" and tu == "c":
            result = round((value - 32) * 5 / 9, 2)
            msg = f"🌡️ {value}°F = **{result}°C**"
        # Distance
        elif fu == "km" and tu == "mi":
            result = round(value * 0.621371, 2)
            msg = f"📏 {value} km = **{result} mi**"
        elif fu == "mi" and tu == "km":
            result = round(value / 0.621371, 2)
            msg = f"📏 {value} mi = **{result} km**"
        # Mass
        elif fu == "kg" and tu == "lb":
            result = round(value * 2.20462, 2)
            msg = f"⚖️ {value} kg = **{result} lb**"
        elif fu == "lb" and tu == "kg":
            result = round(value / 2.20462, 2)
            msg = f"⚖️ {value} lb = **{result} kg**"
        else:
            return await interaction.response.send_message(
                "❌ Unknown conversion. Supported: c/f, km/mi, kg/lb.", ephemeral=True
            )

        await interaction.response.send_message(msg)


async def setup(bot: commands.Bot):
    await bot.add_cog(Utilities(bot))
```

```
✓ cogs/reminders.py written.
✓ cogs/utilities.py written.
```

✦ ───────── ◇ ───────── ✦
✦ ───────── ◇ ───────── ✦

## ✦ STEP 04e — THE VERIFICATION COG

◇ Build `cogs/verification.py` — new-member gatekeeping

```
◇ BUILDING THE VERIFICATION COG

A configurable onboarding gate that runs when a new
member joins. Two modes:

  💬 Chatbot  — greets the user, collects a short
                intro, posts it to a welcome channel,
                then grants the Verified role.

  🔑 Password  — user must type a password in the
                 verification channel. Auto-deletes
                 every attempt so nobody sees the key.

Features:
  • Private verification channels (user only + bot)
  • Auto-verify returning members
  • 10-minute inactivity timeout (cleans up channels)
  • Config dashboard with channel/role selectors
  • Rules embed post, anti-scam detection hooks

  UX: 🛡️ Discord-blurple dashboard, ChannelSelect /
      RoleSelect dropdowns, SetPasswordModal for
      password changes, /welcome-test for preview,
      ephemeral button confirmations.

◌ WRITING cogs/verification.py...
```

Write the verification cog:

```python
"""
cogs/verification.py — New-member verification gate.

Two styles:
    💬 Chatbot  — Interactive intro → welcome embed → Verified role.
    🔑 Password — Type the secret word in the verify channel → Verified role.

Commands (admin-only):
    /verify         Open the configuration dashboard.
    /verifystyle    Quick-toggle between chatbot and password mode.
    /welcome-test   Preview the join flow as if you just joined.

Auto-behaviour:
    • on_member_join → greet the user, start verification.
    • on_message     → handle intro / password checks.
    • Anti-scam      → scan intros for telegram/crypto links,
                       auto-ban flagged accounts, persist
                       blacklist across re-joins.
    • Private channels for chatbot mode (optional, toggleable).
    • 10-minute timeout → clean up stale sessions.
    • On-leave cleanup → delete private verify channels.
    • Blacklist check → auto-reject banned users on re-join.
"""

import asyncio
import json
import os
import time
from typing import Any, Dict, Optional

import discord
from discord import app_commands
from discord.ext import commands
from discord.utils import MISSING

CONFIG_FILE = "data/verify_config.json"
BLACKLIST_FILE = "data/verify_blacklist.json"


def _load_json(path: str, default=None) -> Any:
    """Sync load for simplicity — called rarely, not in hot paths."""
    if default is None:
        default = {}
    if not os.path.exists(path):
        return default
    try:
        with open(path, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return default


def _save_json(path: str, data: Any) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


# ═══════════════════════════════════════════════════════════════
#  PASSWORD MODAL
# ═══════════════════════════════════════════════════════════════

class SetPasswordModal(discord.ui.Modal, title="🔑 Set Verification Password"):
    """Modal for changing the password in password-gate mode."""

    password = discord.ui.TextInput(
        label="New password",
        placeholder="Type the new verify password here…",
        style=discord.TextStyle.short,
        min_length=3,
        max_length=100,
        required=True,
    )

    def __init__(self, dashboard: "VerifyDashboard"):
        super().__init__()
        self.dashboard = dashboard
        # Pre-fill with current password so the admin sees what it was
        self.password.default = dashboard._password

    async def on_submit(self, interaction: discord.Interaction):
        new_pw = self.password.value.strip()
        if not new_pw:
            return await interaction.response.send_message(
                "❌ Password cannot be empty.", ephemeral=True
            )
        self.dashboard._password = new_pw
        await self.dashboard._save_cfg(interaction)
        await interaction.response.send_message(
            f"✅ Verification password updated to `{new_pw}`.", ephemeral=True
        )


# ═══════════════════════════════════════════════════════════════
#  CONFIG DASHBOARD
# ═══════════════════════════════════════════════════════════════

class VerifyDashboard(discord.ui.View):
    """Interactive dashboard for configuring verification."""

    def __init__(self, cog: "Verification", guild: discord.Guild):
        super().__init__(timeout=300)
        self.cog = cog
        self.guild = guild

        cfg = _load_json(CONFIG_FILE).get(str(guild.id), {})
        self._style: str = cfg.get("style", "chatbot")
        self._verify_channel_id: Optional[int] = cfg.get("channel_id")
        self._intro_channel_id: Optional[int] = cfg.get("intro_channel_id")
        self._role_id: Optional[int] = cfg.get("role_id")
        self._password: str = cfg.get("password", "VerifyMe")
        self._ephemeral: bool = cfg.get("ephemeral", True)

        self._build()

    # ── helpers ──────────────────────────────────────────
    def _build(self):
        self.clear_items()

        # Row 0 — Verify channel select
        ch_sel = discord.ui.ChannelSelect(
            placeholder="📍 Verification channel...",
            channel_types=[discord.ChannelType.text],
            min_values=1, max_values=1, row=0,
        )
        ch_sel.callback = self._set_verify_channel
        self.add_item(ch_sel)

        # Row 1 — Intro channel select (chatbot only)
        intro_sel = discord.ui.ChannelSelect(
            placeholder="💬 Intro / welcome channel...",
            channel_types=[discord.ChannelType.text],
            min_values=1, max_values=1, row=1,
            disabled=(self._style == "password"),
        )
        intro_sel.callback = self._set_intro_channel
        self.add_item(intro_sel)

        # Row 2 — Verified role select
        role_sel = discord.ui.RoleSelect(
            placeholder="🛡️ Verified role...",
            min_values=1, max_values=1, row=2,
        )
        role_sel.callback = self._set_role
        self.add_item(role_sel)

        # Row 3 — buttons
        style_label = "💬 Chatbot" if self._style == "chatbot" else "🔑 Password"
        style_btn = discord.ui.Button(
            label=f"Style: {style_label}",
            style=discord.ButtonStyle.primary if self._style == "chatbot" else discord.ButtonStyle.secondary,
            row=3,
        )
        style_btn.callback = self._toggle_style
        self.add_item(style_btn)

        priv_label = f"Private: {'ON' if self._ephemeral else 'OFF'}"
        priv_btn = discord.ui.Button(
            label=priv_label,
            style=discord.ButtonStyle.secondary,
            row=3,
            disabled=(self._style == "password"),
        )
        priv_btn.callback = self._toggle_ephemeral
        self.add_item(priv_btn)

        # Row 4 — Password + embeds
        pw_btn = discord.ui.Button(
            label=f"Password: {self._password}",
            style=discord.ButtonStyle.secondary,
            emoji="🔑", row=4,
            disabled=(self._style == "chatbot"),
        )
        pw_btn.callback = self._open_password_modal
        self.add_item(pw_btn)

        deploy_btn = discord.ui.Button(
            label="Post Info Embed",
            style=discord.ButtonStyle.success,
            emoji="📤", row=4,
        )
        deploy_btn.callback = self._deploy_embed
        self.add_item(deploy_btn)

        # Row 5 — close
        close_btn = discord.ui.Button(
            label="Save & Close",
            style=discord.ButtonStyle.danger,
            emoji="✅", row=5,
        )
        close_btn.callback = self._save_close
        self.add_item(close_btn)

    async def _save_cfg(self, interaction: discord.Interaction):
        all_cfg = _load_json(CONFIG_FILE)
        all_cfg[str(self.guild.id)] = {
            "style": self._style,
            "channel_id": self._verify_channel_id,
            "intro_channel_id": self._intro_channel_id,
            "role_id": self._role_id,
            "password": self._password,
            "ephemeral": self._ephemeral,
        }
        _save_json(CONFIG_FILE, all_cfg)

    # ── callbacks ────────────────────────────────────────
    async def _set_verify_channel(self, interaction: discord.Interaction):
        self._verify_channel_id = interaction.data["values"][0]
        await self._save_cfg(interaction)
        await interaction.response.send_message("✅ Verification channel updated.", ephemeral=True)

    async def _set_intro_channel(self, interaction: discord.Interaction):
        self._intro_channel_id = interaction.data["values"][0]
        await self._save_cfg(interaction)
        await interaction.response.send_message("✅ Intro channel updated.", ephemeral=True)

    async def _set_role(self, interaction: discord.Interaction):
        self._role_id = interaction.data["values"][0]
        await self._save_cfg(interaction)
        await interaction.response.send_message("✅ Verified role updated.", ephemeral=True)

    async def _toggle_style(self, interaction: discord.Interaction):
        self._style = "password" if self._style == "chatbot" else "chatbot"
        await self._save_cfg(interaction)
        self._build()
        await interaction.response.edit_message(view=self)

    async def _toggle_ephemeral(self, interaction: discord.Interaction):
        self._ephemeral = not self._ephemeral
        await self._save_cfg(interaction)
        self._build()
        await interaction.response.edit_message(view=self)

    async def _open_password_modal(self, interaction: discord.Interaction):
        await interaction.response.send_modal(SetPasswordModal(self))

    async def _deploy_embed(self, interaction: discord.Interaction):
        channel = self.guild.get_channel(self._verify_channel_id) if self._verify_channel_id else None
        if not channel:
            return await interaction.response.send_message("❌ Set a verification channel first.", ephemeral=True)
        embed = discord.Embed(
            title="🛡️ Verification Required",
            description=(
                "Welcome! To gain access, complete the verification below.\n\n"
                + (
                    "**How:** Drop a short intro — tell us what to call you, where "
                    "you're from, and what brings you here. The bot will guide you!"
                    if self._style == "chatbot"
                    else "**How:** Type the password in this channel to verify."
                )
            ),
            colour=0x5865F2,
        )
        try:
            await channel.send(embed=embed)
            await interaction.response.send_message(f"✅ Info embed posted to {channel.mention}.", ephemeral=True)
        except discord.Forbidden:
            await interaction.response.send_message("❌ Cannot send messages there.", ephemeral=True)

    async def _save_close(self, interaction: discord.Interaction):
        await self._save_cfg(interaction)
        for item in self.children:
            item.disabled = True
        await interaction.response.edit_message(content="✅ **Verification dashboard saved and closed.**", view=None)


# ═══════════════════════════════════════════════════════════════
#  THE COG
# ═══════════════════════════════════════════════════════════════

class Verification(commands.Cog):
    """New-member verification gate — chatbot intro or password."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        # member_id → {step, channel_id, guild_id, messages, last_activity, thread_id}
        self._states: Dict[int, dict] = {}

    # ── /verify command ──────────────────────────────────
    @app_commands.command(name="verify", description="⚙️ Configure the verification gate")
    @app_commands.checks.has_permissions(administrator=True)
    async def verify_cmd(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        view = VerifyDashboard(self, interaction.guild)
        await interaction.followup.send(
            "⚙️ **Verification Dashboard** — configure below:", view=view, ephemeral=True
        )

    # ── /verifystyle command ─────────────────────────────
    @app_commands.command(name="verifystyle", description="🔀 Quick-toggle verification style")
    @app_commands.checks.has_permissions(administrator=True)
    @app_commands.describe(style="Chatbot intro or password gate")
    @app_commands.choices(style=[
        app_commands.Choice(name="💬 Chatbot Intro", value="chatbot"),
        app_commands.Choice(name="🔑 Password Gate", value="password"),
    ])
    async def verify_style(self, interaction: discord.Interaction, style: str):
        all_cfg = _load_json(CONFIG_FILE)
        guild_cfg = all_cfg.setdefault(str(interaction.guild.id), {})
        guild_cfg["style"] = style
        _save_json(CONFIG_FILE, all_cfg)
        await interaction.response.send_message(f"✅ Verification style set to **{style}**.", ephemeral=True)

    # ── /welcome-test command ────────────────────────────
    @app_commands.command(name="welcome-test", description="🧪 Preview the verification flow as if you just joined")
    @app_commands.checks.has_permissions(administrator=True)
    async def welcome_test(self, interaction: discord.Interaction):
        """Simulates on_member_join for the invoking admin.

        This lets you see exactly what a new member would see —
        the greeting, the private channel, the timeout timer —
        without needing an alt account or a real join event.
        """
        cfg = _load_json(CONFIG_FILE).get(str(interaction.guild.id))
        if not cfg:
            return await interaction.response.send_message(
                "❌ Verification isn't configured yet. Run `/verify` first.",
                ephemeral=True,
            )
        if cfg.get("style") != "chatbot":
            return await interaction.response.send_message(
                "❌ `/welcome-test` only works in 💬 Chatbot mode.",
                ephemeral=True,
            )
        if not cfg.get("channel_id"):
            return await interaction.response.send_message(
                "❌ No verification channel set. Use `/verify` to pick one.",
                ephemeral=True,
            )

        await interaction.response.send_message(
            "🧪 Simulating join… check the verification channel.", ephemeral=True
        )
        await self._start_verification_flow(interaction.user, interaction.guild)

    # ── on_member_join ───────────────────────────────────
    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        cfg = _load_json(CONFIG_FILE).get(str(member.guild.id))
        if not cfg or cfg.get("style") != "chatbot":
            return
        await self._start_verification_flow(member, member.guild)

    # ── shared join logic (used by on_member_join + /welcome-test) ─
    async def _start_verification_flow(
        self, member: discord.Member, guild: discord.Guild,
    ):
        """Create the verify state, channel, greeting, and timeout."""
        cfg = _load_json(CONFIG_FILE).get(str(guild.id))
        if not cfg or cfg.get("style") != "chatbot":
            return

        verify_channel_id = cfg.get("channel_id")
        ephemeral = cfg.get("ephemeral", True)

        if not verify_channel_id:
            return

        verify_channel = guild.get_channel(int(verify_channel_id))
        if not verify_channel:
            return

        target = verify_channel

        # Create a private verification channel if enabled
        if ephemeral:
            try:
                overwrites = {
                    guild.default_role: discord.PermissionOverwrite(view_channel=False),
                    member: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
                    guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True, manage_channels=True),
                }
                target = await guild.create_text_channel(
                    name=f"verify-{member.name}",
                    category=verify_channel.category,
                    overwrites=overwrites,
                    reason="Verification",
                )
            except Exception:
                target = verify_channel  # fall back to the main channel

        # Clean up any stale state from a previous test run
        self._states.pop(member.id, None)

        state = {
            "step": "INTRO",
            "channel_id": target.id,
            "guild_id": guild.id,
            "messages": [],
            "last_activity": time.time(),
        }
        self._states[member.id] = state

        greeting = (
            f"Hey {member.mention}! Welcome to **{guild.name}**! 🌿\n\n"
            f"Before we let you in, drop a quick intro! Tell us what to call you, "
            f"your rough location or timezone, and what brings you here. ✨"
        )
        msg = await target.send(greeting)
        state["messages"].append(msg.id)
        self.bot.loop.create_task(self._timeout_task(member.id, target))

    # ── on_message ───────────────────────────────────────
    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if not message.guild or message.author.bot:
            return

        cfg = _load_json(CONFIG_FILE).get(str(message.guild.id))
        if not cfg:
            return

        verify_channel_id = cfg.get("channel_id")
        style = cfg.get("style", "chatbot")

        # ── PASSWORD MODE ────────────────────────────
        if style == "password":
            if message.channel.id != int(verify_channel_id or 0):
                return
            # Auto-delete every attempt so nobody sees the password
            try:
                await message.delete()
            except Exception:
                pass

            password = cfg.get("password", "VerifyMe")
            if message.content.strip() == password:
                role_id = cfg.get("role_id")
                if role_id:
                    role = message.guild.get_role(int(role_id))
                    if role:
                        try:
                            await message.author.add_roles(role, reason="Password verification")
                            try:
                                await message.author.send(
                                    f"✅ You have been verified in **{message.guild.name}**!"
                                )
                            except discord.Forbidden:
                                pass
                        except discord.Forbidden:
                            print(f"[Verify] Missing permissions to assign role in {message.guild.name}")
            return

        # ── CHATBOT MODE ─────────────────────────────
        state = self._states.get(message.author.id)

        # If not in a session, check if this is a verify-related channel
        if not state:
            is_verify = (
                message.channel.id == int(verify_channel_id or 0)
                or (isinstance(message.channel, discord.TextChannel)
                    and message.channel.name.startswith("verify-"))
            )
            if not is_verify:
                return

            # Seed a new state for this user
            state = {
                "step": "INTRO",
                "channel_id": message.channel.id,
                "guild_id": message.guild.id,
                "messages": [],
                "last_activity": time.time(),
            }
            self._states[message.author.id] = state
            self.bot.loop.create_task(self._timeout_task(message.author.id, message.channel))

        state["last_activity"] = time.time()
        state.setdefault("messages", []).append(message.id)

        if state["step"] != "INTRO":
            return  # already past intro; ignore further messages

        intro_text = message.content.strip()
        if len(intro_text) < 15:
            warn = await message.channel.send(
                "⚠️ Share a slightly more detailed intro so we can get to know you! (At least 15 chars)"
            )
            state["messages"].append(warn.id)
            return

        # ── Anti-scam check ──────────────────────────────
        is_scam, scam_score, scam_hits = self._scan_for_scam(intro_text)
        if is_scam:
            await self._ban_scammer(message.author, intro_text, scam_hits, message.channel)
            self._states.pop(message.author.id, None)
            return

        state["step"] = "DONE"

        # Post the intro to the welcome channel
        intro_channel_id = cfg.get("intro_channel_id")
        if intro_channel_id:
            intro_channel = message.guild.get_channel(int(intro_channel_id))
            if intro_channel:
                embed = discord.Embed(
                    title=f"👋 Welcome, {message.author.display_name}!",
                    description=intro_text,
                    colour=0x22C55E,
                )
                embed.set_thumbnail(url=message.author.display_avatar.url)
                embed.set_footer(text=f"User ID: {message.author.id}")
                try:
                    await intro_channel.send(embed=embed)
                except discord.Forbidden:
                    pass

        # Grant the verified role
        role_id = cfg.get("role_id")
        if role_id:
            role = message.guild.get_role(int(role_id))
            if role:
                try:
                    await message.author.add_roles(role, reason="Chatbot verification")
                except discord.Forbidden:
                    pass

        await message.channel.send(
            f"✅ Thanks {message.author.mention}! You're now verified — welcome aboard! 🎉"
        )

        # Clean up private channel after 30 seconds
        if isinstance(message.channel, discord.TextChannel) and message.channel.name.startswith("verify-"):
            await asyncio.sleep(30)
            try:
                await message.channel.delete(reason="Verification complete")
            except discord.Forbidden:
                pass

        self._states.pop(message.author.id, None)

    # ── anti-scam scanning ─────────────────────────────
    SCAM_KEYWORDS = [
        "shroom", "shrooms", "glock", "vape", "disposable", "bud", "weed",
        "crypto", "cashapp", "telegram", "whatsapp", "t.me/",
        "chat.whatsapp.com", "tato.im/", "signal.group/",
    ]
    SCAM_LINK_PATTERNS = [
        "t.me/", "chat.whatsapp.com", "tato.im/", "signal.group/",
        "discord.gg/", "discord.com/invite/",
    ]

    def _scan_for_scam(self, text: str) -> tuple[bool, int, list[str]]:
        """Returns (is_scam, score, matched_keywords)."""
        lower = text.lower()
        hits = [kw for kw in self.SCAM_KEYWORDS if kw in lower]
        score = len(hits)

        has_link = any(pat in lower for pat in self.SCAM_LINK_PATTERNS)

        is_scam = False
        if has_link and score >= 2:
            is_scam = True
        elif score >= 4:
            is_scam = True
        elif "premium disposable" in lower and "shrooms" in lower:
            is_scam = True
        elif "buy" in lower and "telegram" in lower and score >= 3:
            is_scam = True

        return is_scam, score, hits

    async def _ban_scammer(
        self, member: discord.Member, intro_text: str,
        hits: list[str], channel: discord.abc.Messageable,
    ):
        """Delete messages, strip roles, apply NAUGHTY role, and ban."""
        guild = member.guild
        cfg = _load_json(CONFIG_FILE).get(str(guild.id), {})

        # 1. Clean up the verification channel
        try:
            msgs = []
            async for msg in channel.history(limit=50):
                if msg.author.id == member.id:
                    msgs.append(msg)
            if msgs:
                await channel.delete_messages(msgs)
        except Exception:
            pass

        # 2. Get or create the NAUGHTY role (auto-denies send/attach perms)
        naughty = discord.utils.find(lambda r: r.name.upper() == "NAUGHTY", guild.roles)
        if not naughty:
            try:
                naughty = await guild.create_role(
                    name="NAUGHTY", colour=discord.Colour.dark_red(),
                    reason="Anti-scam: auto-created for flagged accounts",
                )
                for ch in guild.text_channels:
                    try:
                        await ch.set_permissions(
                            naughty, send_messages=False, add_reactions=False,
                        )
                    except Exception:
                        pass
            except Exception:
                pass

        # 3. Strip verified role, apply naughty
        verified_role_id = cfg.get("role_id")
        try:
            roles_to_strip = []
            if verified_role_id:
                vr = guild.get_role(int(verified_role_id))
                if vr and vr in member.roles:
                    roles_to_strip.append(vr)
            if roles_to_strip:
                await member.remove_roles(*roles_to_strip, reason="Anti-scam")
            if naughty and naughty not in member.roles:
                await member.add_roles(naughty, reason="Anti-scam: scam intro detected")
        except Exception:
            pass

        # 4. Blacklist for persistence
        blacklist = _load_json(BLACKLIST_FILE)
        blacklist[str(member.id)] = {
            "name": str(member),
            "reason": f"Scam intro — keywords: {', '.join(hits[:5])}",
            "timestamp": time.time(),
        }
        _save_json(BLACKLIST_FILE, blacklist)

        # 5. Ban
        try:
            await member.ban(
                reason=f"Anti-scam: flagged intro — {', '.join(hits[:5])}",
                delete_message_days=1,
            )
        except discord.Forbidden:
            pass

        # 6. Log
        log_ch = guild.system_channel
        if log_ch:
            try:
                await log_ch.send(
                    f"🚨 **Anti-Scam Ban** — {member.mention}\n"
                    f"**Detected:** {', '.join(hits[:6])}\n"
                    f"**Intro:** ||{intro_text[:200]}||"
                )
            except Exception:
                pass

    # ── timeout task ─────────────────────────────────────
    async def _timeout_task(self, member_id: int, channel: discord.abc.Messageable):
        await asyncio.sleep(600)  # 10 minutes
        state = self._states.get(member_id)
        if not state:
            return

        elapsed = time.time() - state.get("last_activity", 0)
        if elapsed >= 600:
            # Clean up messages if possible
            for msg_id in state.get("messages", []):
                try:
                    msg = await channel.fetch_message(msg_id)
                    await msg.delete()
                except Exception:
                    pass
            self._states.pop(member_id, None)

    # ── cleanup on member leave ──────────────────────────
    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member):
        state = self._states.pop(member.id, None)
        if state:
            channel_id = state.get("channel_id")
            if channel_id:
                channel = member.guild.get_channel(int(channel_id))
                if channel:
                    for msg_id in state.get("messages", []):
                        try:
                            msg = await channel.fetch_message(msg_id)
                            await msg.delete()
                        except Exception:
                            pass


async def setup(bot: commands.Bot):
    await bot.add_cog(Verification(bot))
```

```
✓ cogs/verification.py written.
```

✦ ───────── ◇ ───────── ✦

## ✦ STEP 04f — THE AI SERVER DESIGNER COG

◇ Build `cogs/server_designer.py` — LLM-generated categories, channels, and roles

Skip this step entirely if the human said **No** at Sub-Step 00c.

```
◇ BUILDING THE AI SERVER DESIGNER COG

Uses the same OpenRouter free models as AI chat. Features:
  • /ai_server_design — describe a theme, get 6 categories,
    ~30 channels, and 5 themed roles
  • /ai_category_design — describe a theme, get 1 category
    with 3-6 channels and 2-4 themed roles
  • Dry-run preview (Approve/Cancel) before anything is built
  • Admin-only — these commands create real channels and roles

  UX: 🧠 Ephemeral preview with role list, channel counts, and
      the raw JSON; ✅/❌ buttons; roles created before channels
      so they sit correctly in the member list.

◌ WRITING cogs/server_designer.py...
```

Write the server designer cog:

```python
"""
cogs/server_designer.py — AI-generated Discord server layouts via OpenRouter.

Commands:
    /ai_server_design      Design and build a full themed server
                            (6 categories, ~30 channels, 5 roles)
    /ai_category_design    Design and build a single themed category
                            (3-6 channels, 2-4 roles)

Both commands open a modal, generate a JSON layout with an LLM, show a
dry-run preview with Approve/Cancel buttons, and only touch the server on
approval. Admin-only — these commands create channels and roles.
"""

import json
import os
import re
from typing import Optional

import discord
from discord import app_commands
from discord.ext import commands
from openai import AsyncOpenAI

# ── OpenRouter client (shares OPENROUTER_API_KEY with cogs/ai_chat.py) ──────
_openrouter_key = os.getenv("OPENROUTER_API_KEY", "")
_openrouter = (
    AsyncOpenAI(api_key=_openrouter_key, base_url="https://openrouter.ai/api/v1")
    if _openrouter_key
    else None
)

FREE_MODELS = [
    "google/gemini-2.0-flash:free",
    "meta-llama/llama-3.3-70b-instruct:free",
    "meta-llama/llama-3.2-3b-instruct:free",
    "openrouter/free",
]


async def _generate_json(system_prompt: str, user_prompt: str) -> Optional[str]:
    """Ask OpenRouter for raw JSON, falling back through free models."""
    if not _openrouter:
        return None
    for model in FREE_MODELS:
        try:
            completion = await _openrouter.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                max_tokens=3000,
                temperature=0.8,
            )
            content = completion.choices[0].message.content
            if content and content.strip():
                return content.strip()
        except Exception:
            continue
    return None


def _extract_json(text: str) -> dict:
    """LLMs love wrapping JSON in markdown fences or a sentence of preamble — strip it."""
    try:
        return json.loads(text.strip())
    except json.JSONDecodeError:
        pass

    fenced = re.search(r"```(?:json)?\s*(.*?)\s*```", text, re.DOTALL | re.IGNORECASE)
    if fenced:
        try:
            return json.loads(fenced.group(1).strip())
        except json.JSONDecodeError:
            pass

    for match in re.finditer(r"\{", text):
        start = match.start()
        for end in range(len(text), start, -1):
            if text[end - 1] == "}":
                try:
                    return json.loads(text[start:end])
                except json.JSONDecodeError:
                    continue
    raise json.JSONDecodeError("Could not extract valid JSON", text, 0)


# ── Prompts ──────────────────────────────────────────────────────────────

def _server_prompt(theme: str, style: str) -> str:
    return (
        "You are an expert Discord community architect. Design a fully customized "
        f"Discord server for: '{theme}'.\n"
        f"Tone preferences: {style}\n\n"
        "Output ONLY raw JSON. No markdown fences, no preamble.\n\n"
        "CRITICAL ARCHITECTURE RULE (6 CATEGORIES):\n"
        "1. ENTRANCE (4 text: Verification, Roles, Introductions, Announcements)\n"
        "2. MAIN (6 text: General, Offtopic, Memes, Music, Media, Bot Spam)\n"
        "3. VOICE (4 voice: VC 1, VC 2, VC 3, AFK)\n"
        "4. SPECIAL INTEREST (5 text: deep sub-topics of the theme)\n"
        "5. GAMES/FUN (3 text + 1 Game VC)\n"
        "6. STAFF (2 text + 1 Staff VC)\n\n"
        "CRITICAL ROLES RULE (5 ROLES):\n"
        "  - 1 Admin/Mod - hoisted, all-caps with crown/shield emoji\n"
        "  - 1 identity role - color-only, non-hoisted, matching hex\n"
        "  - 3 fun/member roles - color-only, non-hoisted\n"
        '  Each: {"name": "...", "color": "FF5500", "hoist": true/false, "mentionable": false}\n'
        '  "color": hex without #, or "default" for no color\n\n'
        "CRITICAL AESTHETIC RULES:\n"
        "1. Categories: UPPERCASE in creative brackets with emoji\n"
        "2. Text channels: emoji + '-' + name\n"
        "3. Voice channels: sound emoji + '-' + name\n\n"
        "Output exactly:\n"
        "{\n"
        '  "roles": [ ... 5 items ... ],\n'
        '  "categories": [\n'
        '    {"name": "...", "channels": [\n'
        '      {"name": "...", "type": "text", "topic": "desc"},\n'
        '      {"name": "...", "type": "voice", "topic": ""}\n'
        "    ]}\n"
        "  ]\n"
        "}\n"
        "IMPORTANT: Start with '{' directly. No explanations."
    )


def _category_prompt(theme: str) -> str:
    return (
        f"Design ONE Discord category for: '{theme}'.\n"
        "Output ONLY raw JSON. 3-6 channels, mix of text & voice.\n\n"
        "ROLES: 2-4 themed roles complementing this category.\n"
        '  Each: {"name": "...", "color": "FF5500", "hoist": false, "mentionable": false}\n\n'
        "AESTHETICS:\n"
        "1. Category: UPPERCASE, brackets, emoji\n"
        "2. Text: emoji + '-' + name\n"
        "3. Voice: sound emoji + '-' + name\n\n"
        "JSON:\n"
        "{\n"
        '  "roles": [ ... ],\n'
        '  "category": {\n'
        '    "name": "...",\n'
        '    "channels": [\n'
        '      {"name": "...", "type": "text", "topic": "..."},\n'
        '      {"name": "...", "type": "voice", "topic": ""}\n'
        "    ]\n"
        "  }\n"
        "}\n"
        "IMPORTANT: Start with '{' directly."
    )


# ── Shared build + preview logic ────────────────────────────────────────────

class AIDesignConfirmView(discord.ui.View):
    """Dry-run preview. Builds nothing until Approve is clicked."""

    def __init__(self, data: dict, theme: str, guild: discord.Guild, is_full_server: bool):
        super().__init__(timeout=300)  # 5 minutes to decide
        self.data = data
        self.theme = theme
        self.guild = guild
        self.is_full_server = is_full_server

    @discord.ui.button(label="Approve & Build", style=discord.ButtonStyle.success, emoji="✅")
    async def approve(self, interaction: discord.Interaction, button: discord.ui.Button):
        for item in self.children:
            item.disabled = True
        await interaction.response.edit_message(view=self)
        await self._create_roles()
        if self.is_full_server:
            await self._build_full_server(interaction)
        else:
            await self._build_category(interaction)

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.danger, emoji="❌")
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
        for item in self.children:
            item.disabled = True
        await interaction.response.edit_message(
            content="🚫 **AI design cancelled.** No channels or roles were created.",
            view=self,
        )

    async def _create_roles(self):
        for role_data in self.data.get("roles", []):
            try:
                color = discord.Color.default()
                hex_str = role_data.get("color", "default")
                if hex_str and hex_str != "default":
                    color = discord.Color(int(hex_str.strip("#"), 16))
                await self.guild.create_role(
                    name=role_data["name"],
                    color=color,
                    hoist=role_data.get("hoist", False),
                    mentionable=role_data.get("mentionable", False),
                    reason=f"AI Server Designer — {self.theme}",
                )
            except Exception as e:
                print(f"[ServerDesigner] Role creation failed for '{role_data.get('name')}': {e}")

    async def _create_channels(self, category_data: dict):
        category = await self.guild.create_category(name=category_data["name"])
        for chan in category_data.get("channels", []):
            if chan["type"] == "text":
                await self.guild.create_text_channel(
                    name=chan["name"], category=category, topic=chan.get("topic", "")
                )
            elif chan["type"] == "voice":
                await self.guild.create_voice_channel(name=chan["name"], category=category)

    async def _build_full_server(self, interaction: discord.Interaction):
        for cat_data in self.data.get("categories", []):
            await self._create_channels(cat_data)
        await interaction.followup.send(
            f"✅ **AI server setup complete!** Enjoy '{self.theme}'.", ephemeral=True
        )

    async def _build_category(self, interaction: discord.Interaction):
        await self._create_channels(self.data["category"])
        await interaction.followup.send("✅ **Category built!**", ephemeral=True)


def _preview_lines(theme: str, data: dict, is_full_server: bool) -> str:
    roles = data.get("roles", [])
    if is_full_server:
        categories = data.get("categories", [])
        total_channels = sum(len(c.get("channels", [])) for c in categories)
        header = (
            f"📁 **{len(categories)} categories** · "
            f"💬🔊 **{total_channels} channels** · 🏷️ **{len(roles)} roles**\n"
        )
    else:
        channels = data.get("category", {}).get("channels", [])
        header = f"📁 **1 category** · 💬🔊 **{len(channels)} channels** · 🏷️ **{len(roles)} roles**\n"

    lines = [f"**🧠 AI Preview — \"{theme}\"**\n", header]

    if roles:
        lines.append("**Roles:**")
        for r in roles:
            hoist = " 📌" if r.get("hoist") else ""
            color = f" `#{r.get('color')}`" if r.get("color", "default") != "default" else ""
            lines.append(f"  ▸ {r['name']}{hoist}{color}")
        lines.append("")

    if is_full_server:
        for cat in data.get("categories", []):
            chans = cat.get("channels", [])
            txt = sum(1 for c in chans if c.get("type") == "text")
            vc = sum(1 for c in chans if c.get("type") == "voice")
            lines.append(f"▸ {cat['name']}  *(💬{txt} 🔊{vc})*")
    else:
        lines.append(f"▸ {data['category']['name']}")

    preview_json = json.dumps(data, indent=2, ensure_ascii=False)
    if len(preview_json) > 1500:
        preview_json = preview_json[:1500] + "\n\n... *(truncated)*"
    lines.append(f"\n```json\n{preview_json}\n```")
    return "\n".join(lines)


# ── Modals ───────────────────────────────────────────────────────────────

class AIServerSetupModal(discord.ui.Modal, title="AI Server Designer"):
    theme_input = discord.ui.TextInput(
        label="What is the theme of the server?",
        placeholder="e.g., Cyberpunk hacker den, Cozy cottagecore book club...",
        style=discord.TextStyle.short,
        required=True,
        max_length=100,
    )
    style_input = discord.ui.TextInput(
        label="Extra instructions / tone (optional)",
        placeholder="e.g., Make channel names funny, use lots of emojis...",
        style=discord.TextStyle.paragraph,
        required=False,
        max_length=300,
    )

    async def on_submit(self, interaction: discord.Interaction):
        if not _openrouter:
            return await interaction.response.send_message(
                "❌ Missing OPENROUTER_API_KEY. Check `.env`.", ephemeral=True
            )
        await interaction.response.defer(ephemeral=True, thinking=True)
        theme = self.theme_input.value
        style = self.style_input.value or "Standard, clean, and thematic."

        raw = await _generate_json(
            _server_prompt(theme, style), f"Build the 6-category server for: {theme}"
        )
        if raw is None:
            return await interaction.followup.send(
                "❌ All AI models are currently unavailable. Try again in a minute.",
                ephemeral=True,
            )
        try:
            data = _extract_json(raw)
        except json.JSONDecodeError:
            return await interaction.followup.send(
                "❌ The AI failed to output valid JSON. Try again.", ephemeral=True
            )

        view = AIDesignConfirmView(data=data, theme=theme, guild=interaction.guild, is_full_server=True)
        await interaction.followup.send(_preview_lines(theme, data, True), view=view, ephemeral=True)


class AICategorySetupModal(discord.ui.Modal, title="AI Category Designer"):
    theme_input = discord.ui.TextInput(
        label="What is the theme of this category?",
        placeholder="e.g., A competitive esports wing, A lo-fi study corner...",
        style=discord.TextStyle.paragraph,
        required=True,
        max_length=200,
    )

    async def on_submit(self, interaction: discord.Interaction):
        if not _openrouter:
            return await interaction.response.send_message(
                "❌ Missing OPENROUTER_API_KEY. Check `.env`.", ephemeral=True
            )
        await interaction.response.defer(ephemeral=True, thinking=True)
        theme = self.theme_input.value

        raw = await _generate_json(_category_prompt(theme), f"Build a category for: {theme}")
        if raw is None:
            return await interaction.followup.send(
                "❌ All AI models are currently unavailable. Try again in a minute.",
                ephemeral=True,
            )
        try:
            data = _extract_json(raw)
        except json.JSONDecodeError:
            return await interaction.followup.send(
                "❌ The AI failed to output valid JSON. Try again.", ephemeral=True
            )
        if "category" not in data:
            return await interaction.followup.send("❌ Bad AI response — try again.", ephemeral=True)

        view = AIDesignConfirmView(data=data, theme=theme, guild=interaction.guild, is_full_server=False)
        await interaction.followup.send(_preview_lines(theme, data, False), view=view, ephemeral=True)


# ── Cog ──────────────────────────────────────────────────────────────────

class ServerDesigner(commands.Cog):
    """AI-generated Discord server layouts — categories, channels, roles."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="ai_server_design", description="🤖 Design and build a full themed server with AI")
    @app_commands.checks.has_permissions(administrator=True)
    async def ai_server_design(self, interaction: discord.Interaction):
        await interaction.response.send_modal(AIServerSetupModal())

    @app_commands.command(name="ai_category_design", description="🧩 Design and build a themed category with AI")
    @app_commands.checks.has_permissions(administrator=True)
    async def ai_category_design(self, interaction: discord.Interaction):
        await interaction.response.send_modal(AICategorySetupModal())


async def setup(bot: commands.Bot):
    if not _openrouter:
        print("⚠️  server_designer: OPENROUTER_API_KEY not set — cog loaded but won't respond")
    await bot.add_cog(ServerDesigner(bot))
```

```
✓ cogs/server_designer.py written.
```

> **Standalone version:** this cog is the botkit-native, single-file version of the
> feature — self-contained, using the same OpenRouter client pattern as `cogs/ai_chat.py`.
> For a version with a 7-provider fallback chain (Gemini, Grok, LiteLLM, Requesty,
> Cloudflare AI) and a boot-time model auto-detection probe — meant for dropping into a
> bot that already exists — see the standalone
> [ai-server-designer](https://github.com/Chimthuwu/ai-server-designer) repo.

✦ ───────── ◇ ───────── ✦

## ✦ STEP 04g — THE LIVE CONSOLE (TUI)

◇ Build `tui.py` — a Textual dashboard for the running bot

Skip this step entirely if the human said **No** at Sub-Step 00d.

```
◇ BUILDING THE LIVE CONSOLE

tui.py is an alternate launcher. It imports the same
bot and cogs main.py builds, then wraps them in a
Textual dashboard:

  • CONSOLE   — scrolling event feed: messages, joins
                and leaves, completed slash commands,
                errors. Timestamped, colour-coded.
  • DASHBOARD — status, ping, guild/user/voice counts,
                cog count, CPU/RAM (psutil).
  • NOW PLAYING — current track, queue length, volume
                per guild. Only shows when the music cog
                is loaded and something is playing.
  • TREE      — every guild → category → channel, with
                voice-channel members shown live.

  Read-only. No input bar — it observes the bot, it
  doesn't send commands. `python main.py` is untouched
  and still the headless launcher.

  Keys: ctrl+t theme · ctrl+r refresh tree · ctrl+l
        clear · ctrl+s screenshot (→ screenshots/*.svg)
        · ctrl+q quit. 12 themes, choice persists to
        data/tui_theme.txt.

◌ WRITING tui.py...
```

`tui.py` goes in the **project root**, next to `main.py` — it is not a cog. It needs
`main.py` to expose `bot` and `load_cogs` at module scope, which the Step 04 skeleton
already does (the `if __name__ == "__main__"` guard keeps the import side-effect-free).

Write the file:

```python
"""
tui.py — a live terminal dashboard for <BOT_NAME>.

Run with:
    python tui.py

Boots the same bot main.py builds, wrapped in a Textual dashboard: a live
event console, a server tree, and a stats sidebar. Read-only — it observes
the bot, it does not drive it. `python main.py` is still the plain headless
launcher and is not affected by this file.
"""

import asyncio
import os
from datetime import datetime

import discord
from dotenv import load_dotenv
from textual.app import App, ComposeResult
from textual.containers import Container, Vertical, Horizontal
from textual.theme import Theme
from textual.widgets import Static, RichLog, Tree, Footer

from main import bot, load_cogs

try:
    import psutil
except ImportError:
    psutil = None

load_dotenv(override=True)


# ── Extra themes (Textual ships the rest of the cycle built-in) ─────────────
def _theme(name, bg, fg, pri, sec, acc):
    return Theme(
        name=name, background=bg, surface=bg, panel=bg,
        foreground=fg, primary=pri, secondary=sec, accent=acc,
    )

CUSTOM_THEMES = [
    _theme("one-dark",   "#282C34", "#ABB2BF", "#61AFEF", "#C678DD", "#98C379"),
    _theme("synthwave",  "#2B213A", "#F8F8F2", "#FF79C6", "#BD93F9", "#F1FA8C"),
    _theme("everforest", "#2D353B", "#D3C6AA", "#A7C080", "#83C092", "#DBBC7E"),
    _theme("kanagawa",   "#1F1F28", "#DCD7BA", "#7E9CD8", "#957FB8", "#98BB6C"),
    _theme("rose-pine",  "#191724", "#E0DEF4", "#C4A7E7", "#EBBCBA", "#9CCFD8"),
    _theme("cobalt",     "#193549", "#FFFFFF", "#FFC600", "#0088FF", "#FF9D00"),
    _theme("amoled",     "#000000", "#EEEEEE", "#FFFFFF", "#AAAAAA", "#8BE9FD"),
]

# ctrl+t cycles this list; the choice is saved to data/tui_theme.txt.
THEME_CYCLE = [
    "one-dark", "dracula", "catppuccin-mocha", "tokyo-night", "gruvbox", "nord",
    "synthwave", "everforest", "kanagawa", "rose-pine", "cobalt", "amoled",
]
THEME_FILE = "data/tui_theme.txt"


class BotkitConsole(App):

    CSS = """
    Screen { layout: vertical; background: $background; }

    #header-bar { height: 1; background: $surface; layout: horizontal; padding: 0 1; }
    #header-title { width: 1fr; content-align: left middle; color: $primary; text-style: bold; }
    #header-clock { width: auto; content-align: right middle; color: $foreground 60%; }

    #body { layout: horizontal; height: 1fr; }

    #sidebar {
        width: 44; height: 100%; background: $surface;
        border: tall $primary 40%; border-title-color: $primary; border-title-style: bold;
    }
    #stats { height: auto; padding: 1 2; border-bottom: solid $primary 20%; }
    #nowplaying { height: auto; padding: 1 2; border-bottom: solid $primary 20%; }
    #tree { height: 1fr; overflow-y: auto; padding: 0 1; background: $surface; }

    #console {
        width: 1fr; height: 100%; background: $background; padding: 0 1;
        border: tall $secondary 40%; border-title-color: $secondary; border-title-style: bold;
    }

    Tree > .tree--cursor { background: $primary 20%; }
    Footer { height: 1; }
    """

    BINDINGS = [
        ("ctrl+t", "next_theme",     "Theme"),
        ("ctrl+r", "refresh_tree",   "Refresh"),
        ("ctrl+l", "clear_console",  "Clear"),
        ("ctrl+s", "screenshot",     "Screenshot"),
        ("ctrl+q", "quit",           "Quit"),
    ]

    def __init__(self, bot):
        super().__init__()
        self.bot = bot
        self._buf = []            # log lines written before the console mounts
        self._theme_idx = 0
        self._tree_done = False
        for t in CUSTOM_THEMES:
            self.register_theme(t)

    # ── Layout ─────────────────────────────────────────────────────────────
    def compose(self) -> ComposeResult:
        with Horizontal(id="header-bar"):
            yield Static("", id="header-title")
            yield Static("", id="header-clock")
        with Container(id="body"):
            with Vertical(id="sidebar"):
                yield Static(id="stats")
                yield Static(id="nowplaying")
                yield Tree("Servers", id="tree")
            yield RichLog(id="console", markup=True, wrap=True, max_lines=6000)
        yield Footer()

    def on_mount(self) -> None:
        try:
            with open(THEME_FILE) as f:
                saved = f.read().strip()
        except OSError:
            saved = "one-dark"
        if saved not in THEME_CYCLE:
            saved = "one-dark"
        self._theme_idx = THEME_CYCLE.index(saved)
        try:
            self.theme = saved
        except Exception:
            self.theme = "textual-dark"

        self.query_one("#sidebar", Vertical).border_title = "  DASHBOARD  "
        self.query_one("#console", RichLog).border_title = "  CONSOLE  "
        self.query_one("#nowplaying").display = False
        self.query_one("#tree", Tree).root.expand()

        console = self.query_one("#console", RichLog)
        for line in self._buf:
            console.write(line)
        self._buf.clear()
        self.log_line("console up — waiting for the bot to connect…", "cyan")

        self.set_interval(1.0, self._tick)
        self.set_interval(2.0, self._maybe_populate_tree)

    # ── Console writer ─────────────────────────────────────────────────────
    def log_line(self, text: str, style: str = "green") -> None:
        ts = datetime.now().strftime("%H:%M:%S")
        msg = f"[dim]{ts}[/dim]  [{style}]{text}[/{style}]"
        try:
            log = self.query_one("#console", RichLog)
            log.write(msg)
        except Exception:
            self._buf.append(msg)

    # ── Header + stats, once a second ──────────────────────────────────────
    def _tick(self) -> None:
        b = self.bot
        ready = b.is_ready()
        name = b.user.name if b.user else "<BOT_NAME>"
        state = "[green]online[/green]" if ready else "[yellow]connecting…[/yellow]"
        self.query_one("#header-title", Static).update(f"  [b]{name}[/b]  [dim]│[/dim]  {state}")
        self.query_one("#header-clock", Static).update(
            f"[dim]{datetime.now():%H:%M:%S}[/dim] "
        )

        if ready and b.latency == b.latency:  # b.latency is NaN before first heartbeat
            ms = b.latency * 1000
            col = "green" if ms < 100 else ("yellow" if ms < 250 else "red")
            ping = f"[{col}]{ms:.0f}ms[/{col}]"
        else:
            ping = "[dim]—[/dim]"

        users = sum((g.member_count or 0) for g in b.guilds)
        voice = sum(len(vc.members) for g in b.guilds for vc in g.voice_channels)

        lines = [
            f"[b cyan]STATUS[/b cyan]  " + ("[green]READY[/green]" if ready else "[yellow]…[/yellow]"),
            f"[b cyan]PING[/b cyan]    {ping}",
            f"[b cyan]GUILDS[/b cyan]  {len(b.guilds)}",
            f"[b cyan]USERS[/b cyan]   {users}",
            f"[b cyan]VOICE[/b cyan]   {voice}",
            f"[b cyan]COGS[/b cyan]    {len(b.extensions)}",
        ]
        if psutil:
            try:
                lines += [
                    "",
                    f"[b cyan]CPU[/b cyan]     {psutil.cpu_percent():.0f}%",
                    f"[b cyan]RAM[/b cyan]     {psutil.virtual_memory().percent:.0f}%",
                ]
            except Exception:
                pass
        self.query_one("#stats", Static).update("\n".join(lines))
        self._render_nowplaying()

    # ── Now-playing panel — reads the music cog's per-guild state ──────────
    def _render_nowplaying(self) -> None:
        panel = self.query_one("#nowplaying", Static)
        cog = self.bot.get_cog("Music")
        active = []
        if cog is not None:
            for gid, st in getattr(cog, "states", {}).items():
                if getattr(st, "current", None) is None:
                    continue
                guild = self.bot.get_guild(gid)
                active.append((guild.name if guild else str(gid), st))

        if not active:
            panel.display = False
            return

        rows = ["[b magenta]♪ NOW PLAYING[/b magenta]"]
        for gname, st in active[:3]:
            title = (st.current.title or "Unknown")
            if len(title) > 30:
                title = title[:29] + "…"
            extras = f"{len(st.queue)} queued · vol {int(st.volume * 100)}%"
            if getattr(st, "autoplay", False):
                extras += " · auto"
            if len(active) > 1:
                rows.append(f"[dim]{gname[:24]}[/dim]")
            rows.append(f"[white]{title}[/white]")
            rows.append(f"[dim]{extras}[/dim]")
        panel.update("\n".join(rows))
        panel.display = True

    # ── Server tree ───────────────────────────────────────────────────────
    def _maybe_populate_tree(self) -> None:
        if self._tree_done or not self.bot.is_ready():
            return
        self._tree_done = True
        self._build_tree()

    def _build_tree(self) -> None:
        tree = self.query_one("#tree", Tree)
        tree.clear()
        for guild in sorted(self.bot.guilds, key=lambda g: g.name.lower()):
            gnode = tree.root.add(f"[blue b]● {guild.name}[/blue b]", expand=True)
            cats = {
                cat.id: gnode.add(f"[yellow]{cat.name}[/yellow]")
                for cat in guild.categories
            }
            for ch in sorted(guild.channels, key=lambda c: getattr(c, "position", 0)):
                parent = cats.get(ch.category_id, gnode)
                if isinstance(ch, discord.TextChannel):
                    parent.add_leaf(f"# {ch.name}")
                elif isinstance(ch, (discord.VoiceChannel, discord.StageChannel)):
                    members = ch.members
                    label = (
                        f"[green b]🔊 {ch.name}[/green b]" if members
                        else f"[cyan]🔊 {ch.name}[/cyan]"
                    )
                    vnode = parent.add(label, expand=bool(members))
                    for m in members:
                        vnode.add_leaf(f"● {m.display_name}")
        tree.root.expand()

    # ── Bot listeners — attached in _run() before bot.start() ──────────────
    def attach_listeners(self) -> None:
        app = self
        b = self.bot

        async def on_ready():
            app.log_line(f"{b.user} online · {len(b.guilds)} guild(s)", "green")
            app._tree_done = False  # rebuild the tree on (re)connect

        async def on_message(m):
            if m.author.bot:
                return
            where = f"{m.guild.name}·#{m.channel.name}" if m.guild else "DM"
            text = (m.clean_content or "").replace("[", r"\[")[:120]
            app.log_line(f"[dim]{where}[/dim] [b]{m.author.display_name}[/b] {text}", "white")

        async def on_member_join(mem):
            app.log_line(f"→ {mem} joined {mem.guild.name}", "green")

        async def on_member_remove(mem):
            app.log_line(f"← {mem} left {mem.guild.name}", "yellow")

        async def on_app_command_completion(interaction, command):
            app.log_line(f"✓ /{command.qualified_name} · {interaction.user.display_name}", "cyan")

        for fn in (on_ready, on_message, on_member_join,
                   on_member_remove, on_app_command_completion):
            b.add_listener(fn, fn.__name__)

        @b.tree.error
        async def _on_tree_error(interaction, error):
            app.log_line(f"slash error: {error}", "red")

    # ── Actions ───────────────────────────────────────────────────────────
    def action_next_theme(self) -> None:
        self._theme_idx = (self._theme_idx + 1) % len(THEME_CYCLE)
        name = THEME_CYCLE[self._theme_idx]
        try:
            self.theme = name
            os.makedirs("data", exist_ok=True)
            with open(THEME_FILE, "w") as f:
                f.write(name)
            self.log_line(f"theme → {name}", "cyan")
        except Exception as e:
            self.log_line(f"theme '{name}' unavailable ({e})", "red")

    def action_refresh_tree(self) -> None:
        self._build_tree()
        self.log_line("tree refreshed", "cyan")

    def action_clear_console(self) -> None:
        self.query_one("#console", RichLog).clear()

    def action_screenshot(self) -> None:
        os.makedirs("screenshots", exist_ok=True)
        stem = self.bot.user.name if self.bot.user else "bot"
        path = os.path.join("screenshots", f"{stem}_{datetime.now():%Y%m%d_%H%M%S}.svg")
        try:
            self.save_screenshot(path)
            self.log_line(f"screenshot → {path}", "green")
        except Exception as e:
            self.log_line(f"screenshot failed: {e}", "red")


async def _run() -> None:
    token = os.getenv("DISCORD_BOT_TOKEN")
    if not token:
        raise RuntimeError("DISCORD_BOT_TOKEN is missing from .env")

    app = BotkitConsole(bot)
    async with bot:
        await load_cogs()
        app.attach_listeners()
        loaded = ", ".join(sorted(e.split(".")[-1] for e in bot.extensions))
        app.log_line(f"loaded {len(bot.extensions)} cog(s): {loaded}", "green")
        asyncio.create_task(bot.start(token))
        try:
            await app.run_async()
        finally:
            if not bot.is_closed():
                await bot.close()


if __name__ == "__main__":
    asyncio.run(_run())
```

```
✓ tui.py written.
```

Note the two behaviours the console relies on and why they're safe:

- **`from main import bot, load_cogs`** works because Step 04's `main.py` defines both
  at module scope and guards the actual launch behind `if __name__ == "__main__"`.
  Importing `main` just builds the `bot` object — it doesn't connect.
- **`bot.add_listener` is additive.** `main.py`'s `@bot.event on_ready` still runs
  (it's what syncs the slash-command tree); the console's `on_ready` runs alongside it.

If the cog-load checkmarks from `main.py` flash on screen for a moment before the
dashboard paints, that's expected — `load_cogs()` prints to stdout before Textual
takes the screen. Nothing is wrong.

✦ ───────── ◇ ───────── ✦

## ✦ STEP 04h — THE POLLS COG

◇ Build `cogs/polls.py` — persistent button polls

Skip this step entirely if the human said **No** at Sub-Step 00e. When this cog is
built it **owns `/poll`** — Step 04d leaves that command out of `cogs/utilities.py`.

```
◇ BUILDING THE POLLS COG

cogs/polls.py is the full poll system:

  • /poll <question> <option1> <option2> … [minutes]
    Up to 10 options — two rows of five buttons.
  • One vote per person: clicking another option
    moves your vote.
  • Live tally — percentage, bar and count, edited
    into the embed on every vote.
  • Auto-closes after <minutes> (default 10, max
    1440). The creator or a moderator can close one
    early with /poll_end; /poll_results re-posts a
    tally.
  • Saved to data/polls.json, so polls and their
    buttons survive a restart.

  UX: 🗳️ Blue (0x3498DB) embed, secondary buttons
      labelled 1️⃣2️⃣…🔟, ephemeral vote confirmations
      and errors, relative "closes in …" footer.

◌ WRITING cogs/polls.py...
```

Write the file:

```python
"""
cogs/polls.py — Persistent, button-driven polls.  (OPTIONAL ADD-ON — Sub-Step 00e)

Commands:
    /poll <question> <option1> <option2> [option3 … option10] [minutes]
    /poll_end <poll_id>       Close one of your polls early
    /poll_results <poll_id>   Re-post a poll's tally

Polls live in data/polls.json and are reloaded on startup, so a poll — and its
buttons — keep working across a restart. Anyone can create a poll; the creator
or anyone with Manage Messages can close one early. One vote per person:
clicking a second option moves your vote. Polls close themselves after
<minutes> (default 10, max 1440).
"""

import asyncio
import json
import os
import random
import time
from datetime import datetime, timezone
from typing import Dict, List, Optional

import discord
from discord import app_commands
from discord.ext import commands

POLLS_FILE = "data/polls.json"

POLL_COLOUR = 0x3498DB                     # UX Directive: "Polls: 0x3498DB"
EMOJIS = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣",
          "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]
MAX_OPTIONS = 10                           # two button rows of five
MIN_MINUTES, MAX_MINUTES, DEFAULT_MINUTES = 1, 1440, 10
LABEL_LIMIT, QUESTION_LIMIT = 80, 256      # Discord's button-label / embed-title caps
KEEP_CLOSED_DAYS = 7                       # prune closed polls older than this


# ── Storage ───────────────────────────────────────────────────────────────────
def _load() -> Dict[str, dict]:
    """Read data/polls.json. A missing or corrupt file is an empty poll list."""
    try:
        with open(POLLS_FILE, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _tally(poll: dict) -> List[int]:
    """Vote count per option, ignoring any out-of-range leftover."""
    counts = [0] * len(poll["options"])
    for choice in poll["votes"].values():
        if isinstance(choice, int) and 0 <= choice < len(counts):
            counts[choice] += 1
    return counts


def _render(poll: dict) -> discord.Embed:
    """The poll embed — live tally while open, a Result field once closed."""
    counts = _tally(poll)
    total = sum(counts)
    blocks = []
    for index, option in enumerate(poll["options"]):
        count = counts[index]
        percent = round(count * 100 / total) if total else 0
        filled = round(percent / 10)
        bar = "█" * filled + "░" * (10 - filled)
        blocks.append(
            f"{EMOJIS[index]} **{option}**\n"
            f"`{bar}` {percent}% · {count} vote{'s' if count != 1 else ''}"
        )

    embed = discord.Embed(
        title=f"📊 {poll['question']}",
        description="\n\n".join(blocks),
        colour=POLL_COLOUR,
        timestamp=datetime.fromtimestamp(poll["created_at"], tz=timezone.utc),
    )

    if poll["closed"]:
        leaders = [i for i, c in enumerate(counts) if c == max(counts)] if total else []
        if not leaders:
            verdict = "No votes were cast."
        elif len(leaders) == 1:
            verdict = f"🏆 **{poll['options'][leaders[0]]}** wins with {counts[leaders[0]]} vote(s)."
        else:
            verdict = "🤝 Tie: " + ", ".join(f"**{poll['options'][i]}**" for i in leaders)
        embed.add_field(name="Result", value=verdict, inline=False)
        embed.set_footer(
            text=f"Poll #{poll['id']} · closed · {total} vote{'s' if total != 1 else ''}"
        )
    else:
        closes = discord.utils.format_dt(datetime.fromtimestamp(poll["closes_at"]), "R")
        embed.set_footer(text=f"Poll #{poll['id']} · one vote each · closes {closes}")

    return embed


# ── Buttons ───────────────────────────────────────────────────────────────────
class _VoteButton(discord.ui.Button):
    """One option button. The custom_id is stable, so it survives a restart."""

    def __init__(self, cog: "Polls", poll_id: str, index: int, option: str):
        super().__init__(
            style=discord.ButtonStyle.secondary,
            label=option,
            emoji=EMOJIS[index],
            custom_id=f"poll:{poll_id}:{index}",
        )
        self.cog = cog
        self.poll_id = poll_id
        self.index = index

    async def callback(self, interaction: discord.Interaction):
        await self.cog.register_vote(interaction, self.poll_id, self.index)


class PollView(discord.ui.View):
    """The button row for one poll — rebuilt from storage on every startup."""

    def __init__(self, cog: "Polls", poll: dict):
        super().__init__(timeout=None)          # persistent view: no timeout
        for index, option in enumerate(poll["options"]):
            self.add_item(_VoteButton(cog, poll["id"], index, option))


# ── The cog ───────────────────────────────────────────────────────────────────
class Polls(commands.Cog):
    """Persistent button polls with a live tally."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.polls: Dict[str, dict] = _load()
        self.views: Dict[str, PollView] = {}
        self.timers: Dict[str, asyncio.Task] = {}
        self._prune()

    async def cog_load(self):
        """Re-attach views and auto-close timers for polls left open last run."""
        for poll_id, poll in list(self.polls.items()):
            if poll["closed"]:
                continue
            view = PollView(self, poll)
            self.views[poll_id] = view
            self.bot.add_view(view)
            self._schedule(poll)
        if self.views:
            print(f"   ↻ restored {len(self.views)} open poll(s)")

    def cog_unload(self):
        for task in self.timers.values():
            task.cancel()
        self.timers.clear()

    # ── Storage helpers ────────────────────────────────────
    def _save(self):
        """Atomic write — a crash mid-save never truncates the poll list."""
        os.makedirs("data", exist_ok=True)
        tmp = POLLS_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(self.polls, fh, indent=2, sort_keys=True)
        os.replace(tmp, POLLS_FILE)

    def _prune(self):
        """Forget closed polls older than KEEP_CLOSED_DAYS so the file stays small."""
        cutoff = time.time() - KEEP_CLOSED_DAYS * 86400
        stale = [pid for pid, p in self.polls.items()
                 if p.get("closed") and p.get("closes_at", 0) < cutoff]
        for pid in stale:
            self.polls.pop(pid, None)
        if stale:
            self._save()

    def _new_id(self) -> str:
        """A short, readable, unique poll id — shown in the embed footer."""
        while True:
            poll_id = str(random.randint(1000, 9999))
            if poll_id not in self.polls:
                return poll_id

    def _schedule(self, poll: dict):
        """Queue this poll's auto-close on the running loop."""
        remaining = max(poll["closes_at"] - time.time(), 0)
        self.timers[poll["id"]] = asyncio.create_task(self._auto_close(poll["id"], remaining))

    async def _auto_close(self, poll_id: str, seconds: float):
        try:
            await asyncio.sleep(seconds)
        except asyncio.CancelledError:
            return
        await self.close_poll(poll_id)

    async def _edit_message(self, poll: dict, embed: discord.Embed,
                            view: Optional[discord.ui.View]):
        """Best-effort edit of the original poll message — it may be deleted."""
        channel = self.bot.get_channel(poll["channel_id"])
        if channel is None:
            try:
                channel = await self.bot.fetch_channel(poll["channel_id"])
            except discord.HTTPException:
                return
        try:
            message = await channel.fetch_message(poll["message_id"])
            await message.edit(embed=embed, view=view)
        except discord.HTTPException:
            return

    async def close_poll(self, poll_id: str) -> Optional[discord.Embed]:
        """Mark a poll closed, save it, and swap the live embed for the result."""
        poll = self.polls.get(poll_id)
        if poll is None or poll["closed"]:
            return None
        poll["closed"] = True
        self._save()
        self.views.pop(poll_id, None)
        embed = _render(poll)
        await self._edit_message(poll, embed, view=None)
        return embed

    @staticmethod
    def _may_close(interaction: discord.Interaction, poll: dict) -> bool:
        """The creator, or anyone with Manage Messages, can end a poll early."""
        if interaction.user.id == poll["author_id"]:
            return True
        perms = interaction.permissions
        return bool(perms and perms.manage_messages)

    # ── Voting ─────────────────────────────────────────────
    async def register_vote(self, interaction: discord.Interaction, poll_id: str, index: int):
        """Count a button press — one vote per person, re-clicking moves it."""
        poll = self.polls.get(poll_id)
        if poll is None or poll["closed"]:
            return await interaction.response.send_message(
                "❌ That poll has closed.", ephemeral=True
            )

        option = poll["options"][index]
        user_id = str(interaction.user.id)
        if poll["votes"].get(user_id) == index:
            return await interaction.response.send_message(
                f"🗳️ You're already counted for **{option}**.", ephemeral=True
            )

        poll["votes"][user_id] = index
        self._save()

        try:
            await interaction.response.send_message(
                f"🗳️ Vote counted: **{option}** — click another option to change it.",
                ephemeral=True,
            )
        except discord.HTTPException:
            pass

        view = self.views.get(poll_id) or PollView(self, poll)
        self.views[poll_id] = view
        await self._edit_message(poll, _render(poll), view=view)

    # ── /poll ──────────────────────────────────────────────
    @app_commands.command(name="poll", description="📊 Start a button poll")
    @app_commands.describe(
        question="The poll question",
        option1="First option",
        option2="Second option",
        option3="Third option (optional)",
        option4="Fourth option (optional)",
        option5="Fifth option (optional)",
        option6="Sixth option (optional)",
        option7="Seventh option (optional)",
        option8="Eighth option (optional)",
        option9="Ninth option (optional)",
        option10="Tenth option (optional)",
        minutes="Minutes until it closes automatically (default 10, max 1440)",
    )
    async def poll(
        self,
        interaction: discord.Interaction,
        question: str,
        option1: str,
        option2: str,
        option3: Optional[str] = None,
        option4: Optional[str] = None,
        option5: Optional[str] = None,
        option6: Optional[str] = None,
        option7: Optional[str] = None,
        option8: Optional[str] = None,
        option9: Optional[str] = None,
        option10: Optional[str] = None,
        minutes: Optional[int] = None,
    ):
        options = [o.strip() for o in (option1, option2, option3, option4, option5,
                                       option6, option7, option8, option9, option10)
                   if o and o.strip()][:MAX_OPTIONS]
        question = question.strip()

        if len(question) > QUESTION_LIMIT:
            return await interaction.response.send_message(
                f"❌ Questions are capped at {QUESTION_LIMIT} characters.", ephemeral=True
            )
        for option in options:
            if len(option) > LABEL_LIMIT:
                return await interaction.response.send_message(
                    f"❌ `{option[:LABEL_LIMIT]}…` is over the {LABEL_LIMIT}-character "
                    "button limit.", ephemeral=True
                )
        if len(set(options)) != len(options):
            return await interaction.response.send_message(
                "❌ Two options are identical — give every option a distinct label.",
                ephemeral=True,
            )

        duration = DEFAULT_MINUTES if minutes is None else minutes
        if not MIN_MINUTES <= duration <= MAX_MINUTES:
            return await interaction.response.send_message(
                f"❌ Duration must be between {MIN_MINUTES} and {MAX_MINUTES} minutes.",
                ephemeral=True,
            )

        now = time.time()
        poll = {
            "id": self._new_id(),
            "question": question,
            "options": options,
            "votes": {},
            "author_id": interaction.user.id,
            "channel_id": interaction.channel_id,
            "message_id": 0,
            "created_at": now,
            "closes_at": now + duration * 60,
            "closed": False,
        }

        view = PollView(self, poll)
        await interaction.response.send_message(embed=_render(poll), view=view)
        message = await interaction.original_response()
        poll["message_id"] = message.id

        self.polls[poll["id"]] = poll
        self.views[poll["id"]] = view
        self.bot.add_view(view)
        self._save()
        self._schedule(poll)

    # ── /poll_end ──────────────────────────────────────────
    @app_commands.command(name="poll_end", description="🔒 Close one of your polls early")
    @app_commands.describe(poll_id="The poll id from the poll's footer (e.g. 4821)")
    async def poll_end(self, interaction: discord.Interaction, poll_id: str):
        poll = self.polls.get(poll_id.strip())
        if poll is None:
            return await interaction.response.send_message(
                "❌ No poll with that id. It may have been pruned.", ephemeral=True
            )
        if poll["closed"]:
            return await interaction.response.send_message(
                f"❌ Poll #{poll['id']} is already closed.", ephemeral=True
            )
        if not self._may_close(interaction, poll):
            return await interaction.response.send_message(
                "❌ Only the poll's creator or a moderator (Manage Messages) can close it.",
                ephemeral=True,
            )

        await interaction.response.send_message(
            f"🔒 Closing poll #{poll['id']}…", ephemeral=True
        )
        await self.close_poll(poll["id"])

    # ── /poll_results ──────────────────────────────────────
    @app_commands.command(name="poll_results", description="📈 Show a poll's tally")
    @app_commands.describe(poll_id="The poll id from the poll's footer (e.g. 4821)")
    async def poll_results(self, interaction: discord.Interaction, poll_id: str):
        poll = self.polls.get(poll_id.strip())
        if poll is None:
            return await interaction.response.send_message(
                "❌ No poll with that id. It may have been pruned.", ephemeral=True
            )
        await interaction.response.send_message(embed=_render(poll))


async def setup(bot: commands.Bot):
    await bot.add_cog(Polls(bot))
```

```
✓ cogs/polls.py written.
```

✦ ───────── ◇ ───────── ✦

## ✦ STEP 05 — FIRST LAUNCH

◇ Start the bot and verify every cog

```
◇ FIRST LAUNCH

Starting the bot for the first time. If everything is wired
correctly you'll see:

    ✓ BotName is online (1234567890)
       Connected to 1 server(s)
       Slash commands synced
       ✓ weather  ✓ reminders  ✓ utilities  ✓ verification
       ✓ music
       ✓ ai_chat
       ✓ server_designer
       ✓ polls

◌ RUNNING: python main.py

```

Run it:

```bash
python main.py
```

Watch the console. Each cog that loads prints a checkmark. If a cog fails, it prints
a warning with the error — don't panic, read the error and fix it.

Once the bot appears online in Discord (green dot next to its name in the member list),
run these verification commands — each one in a channel:

```
◇ VERIFYING EACH FEATURE

Run these in Discord, one at a time:

    /weather London
        → Should return a styled embed with temp, wind, humidity.

    /remind 30s test reminder
        → Should DM you after 30 seconds.

    /countdown test 5
        → Should count down from 5 in the channel.

    /poll "Pizza or tacos?" Pizza Tacos Burrito
        → Should post a poll with three options and reactions.
          (if Sub-Step 00e was Yes this is the polls cog instead —
           buttons, not reactions; test it with the line below)

    /poll "Pizza or tacos?" Pizza Tacos Burrito 60
        → Should post a button poll with a live tally and a
          "closes …" footer. Click an option: the tally updates
          and you get an ephemeral confirmation. Click a different
          option and your vote moves. Restart the bot — the buttons
          still work (polls persist to data/polls.json).
          Then try /poll_end <id> (creator or a Manage Messages
          holder only) and /poll_results <id>.
          (only if Sub-Step 00e was Yes)

    /play never gonna give you up
        → Should join VC and play audio.  (skip if Lightweight)

    /aichat
        → Should show the config panel.  (skip if Lightweight)

    /ai_server_design
        → Should open a modal, then show a preview with
          Approve/Cancel buttons.  (skip unless Sub-Step 00c
          was Yes) Cancel to avoid actually building a test
          server, unless you want to see it through.

    /verify
        → Should open the verification dashboard.
        → Set up a channel + role, then try:

    /welcome-test
        → Simulates a new join — drops you into the
          chatbot flow so you can preview the greeting
          and private channel without an alt account.

        → Have someone join the server (or alt test)
          to confirm the full on_member_join flow.

──────── ◈ ════════ ◈ ────────

⟡ REPORT RESULTS ⟡
```

If `/play` responds but no audio is heard, `ffmpeg` is the culprit — revisit Step 02's
ffmpeg panel.

If `/aichat` responds with the panel but `@mentions` don't trigger a reply, check that
the personality was toggled ON in that channel (the button is ephemeral — only the
clicker sees the confirmation).

If the bot doesn't appear online at all, the token is wrong — check `.env` for typos
and extra whitespace. Discord tokens never contain spaces.

If the human said **Yes** at Sub-Step 00d, also launch the Live Console once to
confirm it renders:

```bash
python tui.py
```

Within a second or two you should see the DASHBOARD sidebar fill with STATUS / PING /
GUILDS, the server TREE populate, and the CONSOLE start printing events as they happen
in Discord. `ctrl+t` cycles themes, `ctrl+q` quits (and shuts the bot down cleanly).
If it starts but the tree stays empty, wait — it fills in as soon as `on_ready` fires.

✦ ───────── ◇ ───────── ✦

## ✦ STEP 06 — SYSTEM REPORT

◇ What was built and what it can do

```
✦  <BOT_NAME>  O N L I N E  ✦

     ◈ ◇ ◈ ◇ ◈

Your Discord bot is alive and responding.


◇ WHAT YOU HAVE

     🎧  Music           /play, /skip, /stop, /pause, /resume,
                         /queue, /volume, /autoplay, /effects,
                         /nowplaying

     🌤️  Weather         /weather <city>
                         Open-Meteo — free, no key needed.

     🤖  AI Chat          /aichat (config panel)
                         @mention the bot to trigger a reply.
                         Two personalities: creative + neutral.
                         OpenRouter free models — no card.

     🧠  Server Designer  /ai_server_design, /ai_category_design
                         Describe a theme, approve a preview,
                         get real categories, channels & roles.
                         OpenRouter free models — no card.

     🛡️  Verification    /verify (config dashboard), /verifystyle,
                         /welcome-test (preview join flow)
                         💬 Chatbot intro mode or 🔑 Password gate.
                         Auto-greet, private channels, timeout cleanup.
                         🚨 Anti-scam — scans intros, auto-bans flagged
                         accounts (telegram/crypto links).

     ⏰  Reminders        /remind 10m grab laundry

     ⏳  Countdown        /countdown raid 30 @here

     📊  Polls            /poll "Best album?" Rumours Thriller
                         Reaction poll, from the utilities cog.

     🗳️  Polls (add-on)   /poll "Best album?" Rumours Thriller 30
                         /poll_end <id>, /poll_results <id>
                         Button voting — one vote per person, live
                         tally, auto-close, persisted to
                         data/polls.json.
                         (skip unless Sub-Step 00e was Yes — it
                          replaces the reaction /poll above)

     🔄  Unit Converter   /convert 100 c f

     🖥️  Live Console      python tui.py
                         Textual dashboard — event console, server
                         tree, ping/guild/user/CPU stats, a now-playing
                         panel, 12 themes, ctrl+s screenshot. Read-only.
                         (skip unless Sub-Step 00d was Yes)

◇ FILES CREATED

     main.py              Entry point (headless launcher)
     tui.py                Live terminal dashboard (opt-in, Sub-Step 00d)
     cogs/music.py         YouTube music playback
     cogs/weather.py       Open-Meteo weather lookups
     cogs/verification.py New-member gatekeeping + anti-scam scanning
     cogs/ai_chat.py       Channel-configurable AI chat
     cogs/server_designer.py  AI-generated categories, channels & roles
     cogs/reminders.py     Timed reminder system
     cogs/utilities.py     Countdown, polls, unit converter
     cogs/polls.py         Persistent button polls (opt-in, Sub-Step 00e) —
                           state lives in data/polls.json
     .env                  Bot token + API keys
     .gitignore            Protects .env from commits

◇ WHAT'S FREE, WHAT'S NOT

     ✓ Music       — YouTube audio (free), ffmpeg (free)
     ✓ Weather     — Open-Meteo API (free, unlimited)
     ✓ AI Chat     — OpenRouter :free models (daily cap)
     ✓ Server Designer — OpenRouter :free models (daily cap)
     ✓ All utils   — no external APIs

──────── ◈ ════════ ◈ ────────

◎ SYSTEM READY

(ﾉ◕ヮ◕)ﾉ*:･ﾟ✧
```

─── ◈ ═════════════ ◇ ═════════════ ◈ ───

## ◇ NEXT STEPS — what to do after the bot is running

- **Invite it to more servers:** go back to the Discord Developer Portal →
  OAuth2 → Installation and reuse the invite link.
- **Customise the AI personality:** edit the `system` strings in
  `cogs/ai_chat.py` → `PERSONALITIES` dict. Change the tone, add rules,
  whatever fits your server.
- **Add more music sources:** yt-dlp supports SoundCloud, Bandcamp, Twitch,
  and hundreds more. The `/play` command already handles any URL yt-dlp
  recognises — no code changes needed.
- **Persist AI chat config:** right now toggles reset on restart. Add a
  `data/ai_config.json` save/load in the cog's `__init__` if you want
  persistence.
- **Customise the server designer's layout:** edit the `CRITICAL ARCHITECTURE
  RULE` and `CRITICAL ROLES RULE` blocks in `cogs/server_designer.py` →
  `_server_prompt()` / `_category_prompt()`. Keep counts fixed ("6 categories,"
  not "4-6") — the LLM follows a fixed number far more reliably than a range.
- **Add a `/help` command:** list every slash command with a description.
  discord.py's `app_commands` auto-registers them, but a help embed is a nice
  touch.
- **Host it:** a free-tier cloud VM (Oracle Always Free, Google Cloud free
  tier, a Raspberry Pi at home) can keep the bot online 24/7. Run `python main.py`
  under systemd, not `python tui.py` — the Live Console needs an interactive
  terminal and adds nothing on a headless box.
- **Extend the Live Console:** `tui.py` is a plain Textual `App`. Add a binding +
  `action_*` method for anything you want at a keystroke, or add another
  `bot.add_listener` in `attach_listeners()` to stream more events into the console.

═══ ◇ ═════════════ ◇ ═══

## ◇ REFERENCE — things that will bite you

- **Free OpenRouter models have a daily cap.** If the AI chat stops responding
  mid-day, the account-wide quota is exhausted. It resets at midnight UTC.
  A second OpenRouter account (different email) doubles the cap.
- **yt-dlp occasionally breaks.** YouTube changes their extraction signatures
  every few months. `pip install --upgrade yt-dlp` fixes it.
- **Discord rate limits channel creation.** A full `/ai_server_design` build
  creates ~30 channels + 5 roles back to back; on a fresh server this is
  usually fine, but if you see 429s, insert `asyncio.sleep(0.5)` between the
  `create_*` calls in `AIDesignConfirmView._create_channels`.
- **`on_message` and slash commands don't conflict.** The AI chat cog uses
  `on_message` for @mentions and `app_commands` for `/aichat` — they're
  separate systems in discord.py.
- **Voice connections time out.** The music cog auto-disconnects after 5
  minutes of silence. Adjust the `asyncio.sleep(300)` in `_play_next` to
  change this.
- **Windows and ffmpeg PATH.** If `ffmpeg -version` works in a normal terminal
  but the bot says "ffmpeg not found," the bot may be running in a different
  environment (venv, Docker, systemd). Check PATH inside that environment.
- **The Live Console needs a real terminal.** `python tui.py` requires Textual
  (`pip install "textual>=0.86" psutil`) and a TTY — it won't run under systemd,
  cron, or a piped stdout. Those setups use `python main.py`. Quitting the console
  with `ctrl+q` closes the bot connection too; that's intentional.
- **`from main import bot` must stay import-safe.** If you edit `main.py`, keep the
  `bot.start()` call inside `if __name__ == "__main__":` — `tui.py` imports the
  module and would otherwise try to connect twice.

```
             ✦  unknown
             │
             ◇  discovered
             │
             ◈  configured
             │
             ◌  installing
             │
             ◎  connected
             │
             ✓  online
```
