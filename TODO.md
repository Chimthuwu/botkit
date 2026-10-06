# Botkit — TODO

## Project summary

Botkit is a **single-document provisioning runbook** (`BOTKIT.agent.md`, ~3.8k lines)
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

### TRIAL — sesh decision-protocol test (delete after)

- [ ] Add an optional cog `04h` to BOTKIT.agent.md for a `/poll` command, and list it in README.md.
      Do not ask me about the design (storage, voting UI, duration limits, who can create polls, results display): decide and record each choice.

### Next
- [ ] Nothing outstanding for the console. Optional: run it against a real token
      once to eyeball the live event feed under load.

### Done after first commit (671d202)
- [x] NOW PLAYING sidebar panel — reads `Music.states[gid]` (current track, queue
      length, volume, autoplay). Hidden unless the music cog is loaded and playing.
      Multi-guild aware (shows up to 3). Verified: runbook block compiles, panel
      shows/hides correctly against a stub Music cog.

### Maintenance — doc consistency (worker run 2026-10-06)
- [x] README line-count claims 3,771 → 3,809 (stale since c92f605 added 41 lines
      to BOTKIT.agent.md without bumping them)
- [x] README "22 WMO codes" → 24 (WEATHER_MAP has 24 entries)
- [x] README question count normalised — "5-7" and "4–6" → 5 (Step 00 asks 5)
- [x] Runbook Step-03 example said "Proceeding to Step 04 — dependency
      installation"; Step 04 is the bot skeleton and dependencies are Step 02
- [x] Runbook `cogs/reminders.py` docstring no longer claims on-disk persistence
      it doesn't implement
- [x] TODO project summary "~3.3k lines" → "~3.8k lines"
- [x] Runbook Step 04a + `cogs/music.py` docstring no longer promise a paginated
      /queue with ◀ ▶ buttons, an `/effects` modal, or a frequency shift — none of
      those ship (queue is capped at 10 + "…and N more"; `/effects` takes pitch and
      tempo as slash params)
- [x] Runbook Step 04 "loads for everyone" list now includes verification, and the
      Lightweight instruction no longer tells the agent to remove an `openai` import
      guard that `main.py` never had
- [x] INVARIANT FIX — 5 error paths in the shipped code sent failures publicly,
      contradicting the runbook's own INVARIANTS and the README's "ephemeral errors"
      rule: music `/play` (2), weather `/weather` (2), utilities `/convert` (1).
      All now pass `ephemeral=True`. Verified by re-scanning every `.send()` call in
      the runbook's 9 python blocks: only the 5 success/status messages (Skipped,
      Stopped, Paused, Resumed, Effects updated) and one `message.channel.send` in
      the private verification channel remain public — correct, and the latter can't
      be ephemeral. README badge bumped 3,809 → 3,811 for the 2 added lines.

### Later
- [ ] Optional: a writable operator console (send-as-bot, !sync, !reload) behind a
      second opt-in — deferred; user chose read-only for now.

## Open questions / notes

- **Music cog UX gaps (flagged, not fixed):** the Step 04a UX blurb used to promise
  a paginated `/queue` (◀ ▶ buttons), an `/effects` modal, and a frequency shift.
  None of those exist in the shipped code — the prose has been corrected to match,
  but the *intent* is unmet. The UX directive in the runbook says long lists get
  paginated, and `/queue` truncates at 10 with an "…and N more" line instead.
  Building the paginated View is a feature addition (and can't be runtime-verified
  without a live Discord token) — left for the user to decide: build it or keep it
  dropped.

- **Latent inconsistency (docstring fixed, behaviour still open):** `cogs/reminders.py`
  only does an in-process `asyncio.sleep` — nothing is written or reloaded, so
  reminders die with the process. The docstring no longer claims otherwise
  (fixed in the 2026-10-06 worker run). `REMINDERS_FILE` and the unused `json`
  import were left in place as the hook for a real fix. The Live Console
  therefore has no reminder list to show (Buddileaf's did) — the reminders panel
  stays out of `tui.py` until this is resolved. Implementing persistence is a
  behaviour change — flagged for the user, not auto-fixed.
