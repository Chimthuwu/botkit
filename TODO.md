# Botkit — TODO

## Project summary

Botkit is a **single-document provisioning runbook** (`BOTKIT.agent.md`, ~4.3k lines)
that an AI coding agent executes to build a Discord bot from an empty folder:
music, weather, AI chat, AI server designer, verification, reminders, and utility
commands. `README.md` is the human-facing overview. There is no application code in
this repo — the runbook writes every file inline.

## Current status

- Runbook covers Step 00 → Step 06 (intent → discord setup → deps → creds →
  skeleton → cogs 04a–04h → first launch → system report).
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

- [x] Add an optional cog `04h` to BOTKIT.agent.md for a `/poll` command, and list it in README.md.
      Do not ask me about the design (storage, voting UI, duration limits, who can create polls, results display): decide and record each choice.
      → Done 2026-10-07 (worker run, `master`). Every design question was decided and
        recorded — see "Decisions made (review me)" below; the checkpoint commit is
        `e0f4884`. Test complete: this section is safe to delete.

### Done — polls add-on, Step 04h (worker run 2026-10-07)

- [x] Sub-Step 00e — opt-in question for the full poll system (`<WANT_POLLS>`)
- [x] Step 02 — note that the add-on needs no extra packages
- [x] Step 04 — `cogs.polls` loader block, gated on `<WANT_POLLS>`
- [x] Step 04d — `cogs/utilities.py` drops its own `/poll` when the add-on is on,
      so two commands never share the name; poll embed colour corrected to the UX
      Directive's `0x3498DB` (was blurple `0x5865F2`)
- [x] Step 04h — `cogs/polls.py` written inline (382 lines): `/poll` (≤10 options),
      `/poll_end`, `/poll_results`, button voting, live tally, auto-close,
      `data/polls.json`
- [x] Step 05 — verification lines for the add-on + expected console output
- [x] Step 06 — report rows for the add-on and the new file
- [x] Runbook OBJECTIVE — the add-on listed beside the Live Console
- [x] README — feature-grid row, file index (04h + new line count 4,316),
      architecture diagram, opt-in sentence, question count 5 → 6, badge, banner
- [x] Verified — 10/10 python fences `py_compile` clean; the 04h block is
      byte-identical to a source file that passed 62 offline functional checks
      against discord.py 2.7.1 (creation, persistence, one-vote-per-person, vote
      moves, close permissions, validation, 2-row button wrap, restart restore,
      auto-close firing, pruning, corrupt-file recovery); 25/25 error paths ephemeral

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

### Done — discovery pass (worker run 2026-10-07)

- [x] **Fixed a malformed fence at the top of `BOTKIT.agent.md`** — the title panel had
      no opening fence (missing since the initial commit, `a2e8204`), so CommonMark
      paired its closing fence with the next one and swallowed the Audience paragraph
      plus 16 `##` headings into a code block — they never rendered as headings. One
      added line restores all 38 headings. Found by the new checker.
- [x] **Added `tools/check_runbook.py`** — the repo's first self-check: compiles every
      python fence, flags error paths that aren't `ephemeral=True`, compares the
      README's line-count claims against the real file, checks every
      `load_extension()` has a block that writes that cog, and catches a deleted
      closing fence (detected as a block swallowing a `##` heading). Verified against
      7 seeded defects — all 7 caught — and 0 problems on the clean runbook.

## Inbox (agent-proposed)

- [ ] **Password mode arms with a documented default (`VerifyMe`)** [P2] [security] [size:S]
      Why: `cfg.get("password", "VerifyMe")` appears in both the dashboard and the
      `on_message` gate, so switching `/verifystyle` to password without opening the
      modal leaves a password that anyone who has read this runbook knows guarding the
      server.
      Done when: with no password saved, password mode either refuses with an ephemeral
      "set a password first" or generates a random one and shows it once to the admin.
      Hints: `VerifyDashboard.__init__` (~line 2218) and `on_message` (~line 2533);
      `SetPasswordModal` already exists.
- [ ] **AI-chat config panel uses `0x00FF00`, outside the UX palette** [P3] [cosmetic] [size:S]
      Why: the directive assigns AI Chat `0x9B59B6`/`0x3498DB` and Success `0x22C55E`;
      pure green is the only colour in the runbook that matches no palette entry (the
      utilities `/poll` blurple was corrected in this run's 04h work).
      Done when: `/aichat` uses a palette colour and `0x00FF00` is gone.
      Hints: `cogs/ai_chat.py` config panel, ~line 1713.
- [ ] **Step 02 installs unpinned while the shipped code needs discord.py 2.x and openai 1.x** [P3] [dependencies] [size:S]
      Why: `pip install discord.py python-dotenv yt-dlp aiohttp openai` has no version
      floors, but the code uses `app_commands`/`discord.ui` (2.0+) and `AsyncOpenAI`
      (1.0+); only `textual` is floored. A stale environment fails at import with a
      confusing traceback.
      Done when: the Step 02 panel and command name floors (`discord.py>=2.4`,
      `openai>=1.0`) and say why.
      Hints: Step 02 panel + command; the README requirements table too.
- [ ] **16 broad `except Exception: pass` blocks can hide anti-scam failures** [P3] [code audit] [size:M]
      Why: if `guild.create_role("NAUGHTY")` fails, the anti-scam action becomes a
      silent no-op — the channel still gets a "🚨 Anti-Scam Ban" post while the member
      keeps their roles, and nothing is logged.
      Done when: the anti-scam path prints a one-line warning on failure (and the other
      broad handlers are narrowed where they mask a real fault).
      Hints: lines 1123, 1659, 2484, 2528, 2684, 2700, 2702, 2717, 2747, 2764, 2781,
      2880, 3374, 3398, 3437.

## Decisions made (review me)

- **2026-10-07 · `/poll` cog 04h design** — the design questions the TRIAL task
  asked not to be asked about: storage, voting UI, duration limits, who may create
  and close a poll, results display, and the `/poll` name clash with
  `cogs/utilities.py`. The full question set, every option, the recommendation and
  the choice (with reasons) are in the checkpoint commit body `e0f4884`
  (`DECISION: /poll cog 04h — design questions …`). Chosen: JSON persistence in
  `data/polls.json`; button `View` with `poll:<id>:<index>` custom_ids so votes
  survive a restart; a `minutes` parameter defaulting to 10 (min 1, max 1440);
  anyone can create a poll, the creator or a Manage Messages holder can close it;
  a live tally plus a Result field and `/poll_results`; and the add-on owns
  `/poll` — Step 04d writes `cogs/utilities.py` without its own when 00e is Yes.
  Revert point: `git reset --hard e0f4884` if the whole thing is unwanted — nothing
  was built before that commit.
