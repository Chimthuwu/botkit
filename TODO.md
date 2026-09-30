# Botkit — TODO

## Project summary

Botkit is a **single-document provisioning runbook** (`BOTKIT.agent.md`, ~3.3k lines)
that an AI coding agent executes to build a Discord bot from an empty folder:
music, weather, AI chat, AI server designer, verification, reminders, and utility
commands. `README.md` is the human-facing overview. There is no application code in
this repo — the runbook writes every file inline.

## Current status

- Runbook covers Step 00 → Step 06 (intent → discord setup → deps → creds →
  skeleton → cogs 04a–04g → first launch → system report).
- **Done:** optional Textual **Live Console** (read-only TUI dashboard modelled on
  `z:\BUDDILEAF\tui.py`), incl. a NOW PLAYING panel wired to the music cog.
  Committed at 671d202 + a follow-up for the music panel.

## Now / Next / Later

### Now — Live Console add-on  ✅ complete
- [x] Study Buddileaf's `tui.py` + how it wires into the bot loop
- [x] Decisions (asked user): opt-in add-on · read-only dashboard (no input bar) ·
      ~12 curated themes
- [x] Sub-Step 00d — ask the human whether they want the Live Console
- [x] Step 02 — conditional `pip install "textual>=0.86" psutil`
- [x] Step 04g — write `tui.py` inline (Textual App: header, stats sidebar,
      server tree, live event console, 12 themes, screenshot)
- [x] Step 05 — add a `python tui.py` verification line
- [x] Step 06 — list `tui.py` + the console in the system report
- [x] REFERENCE / NEXT STEPS — note about Textual + the console
- [x] README.md — feature grid row, file index entry, runbook-flow entries,
      architecture diagram, requirements table, badge (3,771)
- [x] Smoke test — stub `main.py` + extracted `tui.py`: `py_compile` clean,
      `App.run_test()` mounts, all 12 themes resolve, actions + listeners fire.
      Preview SVG rendered.

### Next
- [ ] Nothing outstanding for the console. Optional: run it against a real token
      once to eyeball the live event feed under load.

### Done after first commit (671d202)
- [x] NOW PLAYING sidebar panel — reads `Music.states[gid]` (current track, queue
      length, volume, autoplay). Hidden unless the music cog is loaded and playing.
      Multi-guild aware (shows up to 3). Verified: runbook block compiles, panel
      shows/hides correctly against a stub Music cog.

### Later
- [ ] Optional: a writable operator console (send-as-bot, !sync, !reload) behind a
      second opt-in — deferred; user chose read-only for now.

## Open questions / notes

- **Latent inconsistency (not fixed):** `cogs/reminders.py` docstring claims
  "Reminders persist in data/reminders.json and survive restarts" but the
  implementation only does an in-process `asyncio.sleep` — nothing is written or
  reloaded. The Live Console therefore has no reminder list to show (Buddileaf's
  did). Left the reminders panel out of `tui.py`. Fixing the cog to actually
  persist is a behaviour change — flagged for the user, not auto-fixed.
