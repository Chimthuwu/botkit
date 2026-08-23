# 🤖 AI-Powered Discord Server Designer — Integration Guide

> **Audience:** Developers integrating LLM-driven Discord server/channel creation into their
> own bots. This guide is extracted from a working production bot — every code path shown
> here runs daily against free-tier models.

---

## ◇ What This Feature Does

Two slash-command-backed modals that let server admins type a theme ("Cyberpunk
megacorp", "Cozy cottagecore book club") and have an LLM design and **build** matching
Discord channels and roles live:

| Feature | Trigger | Output |
|---|---|---|
| **AI Server Setup** (`AIServerSetupModal`) | A theme name + optional tone/style | 6 categories × ~5 channels + **5 themed roles** — ~30 channels |
| **AI Category Setup** (`AICategorySetupModal`) | A single category theme | 1 category with 3–6 channels + **2–4 matching roles** |

The LLM outputs **raw JSON**. The bot shows a **rich preview** listing every category,
channel, and role — with Approve / Cancel buttons — before touching the server.
On approval it calls `guild.create_role()`, `guild.create_category()`,
`guild.create_text_channel()`, and `guild.create_voice_channel()` — zero manual work.

At boot, `ai_client.py` runs a **model auto-detection probe** that discovers every live
`:free` OpenRouter model and ranks them by JSON-generation reliability, so the fallback
chain always picks the best available model without hardcoding.

---

## ◇ Architecture at a Glance

```
  Discord Modal → AIServerSetupModal.on_submit()
         │
         ▼
  generate_ai_layout(theme, style)
         │
         ▼
  ai_client.get_unified_ai_response()
         │  (uses auto-detected best :free model from probe)
         ▼
  ┌─────────────────────────────────────────┐
  │  Provider Fallback Chain (in order):    │
  │  1. Gemini (free)                       │
  │  2. OpenAI                              │
  │  3. Grok                                │
  │  4. OpenRouter (ranked probe list)      │
  │  5. LiteLLM                             │
  │  6. Requesty                            │
  │  7. Cloudflare AI                       │
  └─────────────────────────────────────────┘
         │
         ▼
  extract_and_load_json(raw_response)
         │
         ▼
  ✦ RICH PREVIEW (AIDesignConfirmView)
    • Lists every category, channel count, role name + color
    • Approve ✅ → builds everything
    • Cancel  ❌ → nothing created, 5-minute timeout
         │
         ▼
  guild.create_role()  →  guild.create_category()
    → create_text_channel() / create_voice_channel()
```

---

## ◇ Prerequisites

- Python 3.10+
- `discord.py` 2.x (with `app_commands` support)
- `openai` Python SDK (`pip install openai`)
- `python-dotenv` for key management
- For Google Gemini: `google-genai` (`pip install google-genai`)
- A free OpenRouter account → [openrouter.ai/settings/keys](https://openrouter.ai/settings/keys)
- (Optional) Free accounts at Google AI Studio, Groq, Cloudflare for extra resilience

> **Model auto-detection at boot:** `ai_client.py` ships with
> `probe_openrouter_json_models()` — call `launch_startup_probe(loop=bot.loop)` in
> `on_ready`. The probe fetches the OpenRouter catalog, tests every `:free` model with a
> minimal JSON prompt, and ranks them into three tiers. The ranked list replaces the old
> hardcoded model list in `get_unified_ai_response()`, so your bot always picks the best
> available model without weekly manual updates.

---

## ◇ Step 1 — Environment Variables

Create or update your `.env` file. **Only `OPENROUTER_API_KEY` is strictly required**
for the free-model path; every other provider adds resilience.

```env
# REQUIRED — free tier, no card needed:
OPENROUTER_API_KEY=sk-or-v1-...

# Optional extra buckets (all free):
GOOGLE_API_KEY=AIza...                          # https://aistudio.google.com/apikey
GROK_API_KEY=xai-...                            # https://console.x.ai
LITELLM_API_KEY=sk-...                          # https://api.litellm.ai
LITELLM_BASE_URL=https://api.litellm.ai/v1
REQUESTY_API_KEY=sk-...                         # https://router.requesty.ai
CLOUDFLARE_ACCOUNT_ID=...                       # https://dash.cloudflare.com
CLOUDFLARE_API_TOKEN=...                        # Same page → API Tokens

# Legacy alias — still read by the cog for backwards compat:
SERVERSETUP_COG_OPENROUTER_API=sk-or-v1-...
```

> **⚠️ Never commit `.env` to git.** Ensure `.gitignore` contains `.env` before proceeding.

---

## ◇ Step 2 — The AI Client (`ai_client.py`)

This is the **core reusable module**. Copy it into your project. It provides:

### 2.1 Client Initialization (boot-time, side-effect-free)

```python
import os
from dotenv import load_dotenv
load_dotenv(override=True)

from openai import AsyncOpenAI

# Each provider is initialized only if its key is present
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY") or os.getenv("SERVERSETUP_COG_OPENROUTER_API")

client_openrouter = None
if OPENROUTER_API_KEY:
    client_openrouter = AsyncOpenAI(
        api_key=OPENROUTER_API_KEY,
        base_url="https://openrouter.ai/api/v1"
    )

# Repeat for: client_gemini, client_openai, client_grok,
#             client_litellm, client_requesty, client_cloudflare
```

### 2.2 The Fallback Generator (`get_unified_ai_response`)

The key function — call it from anywhere:

```python
async def get_unified_ai_response(
    messages: list[dict[str, str]],
    max_tokens: int = 1000,
    temperature: float = 0.8,
    model_override: str | None = None
) -> str | None:
```

| Parameter | Use |
|---|---|
| `messages` | Standard `[{"role": "system", ...}, {"role": "user", ...}]` format |
| `max_tokens` | Cap the response. 3,000 for server JSON is safe. |
| `temperature` | 0.8 works well for creative channel naming. |
| `model_override` | Force a specific model ID. Omit to use the auto-detected best model. |

**How the chain works — with auto-detection:**

1. Tries **Gemini** first (fastest free option with high rate limits).
2. Falls back to **OpenAI** (if a paid key exists).
3. Falls back to **Grok** (x.ai).
4. Tries **OpenRouter** — uses the **auto-detected ranked model list** from the boot
   probe (Tier 1 → Tier 2 → Tier 3), with hardcoded fallbacks at the tail. If
   `model_override` is set, it's moved to position 0.
5. Falls back to **LiteLLM**, **Requesty**, **Cloudflare AI**.

Each provider tries multiple model IDs internally. Returns `None` only if everything is exhausted.

### 2.3 JSON Extraction Utility

LLMs frequently wrap JSON in markdown fences or preambles. This handles cleanup:

```python
import re, json

def extract_and_load_json(text: str):
    # 1. Try direct parse
    try:
        return json.loads(text.strip())
    except json.JSONDecodeError:
        pass

    # 2. Try extracting from ```json ... ``` block
    markdown_match = re.search(r'```(?:json)?\s*(.*?)\s*```', text, re.DOTALL | re.IGNORECASE)
    if markdown_match:
        try:
            return json.loads(markdown_match.group(1).strip())
        except json.JSONDecodeError:
            pass

    # 3. Find the first { ... } substring that parses
    for match in re.finditer(r'\{', text):
        start_idx = match.start()
        for end_idx in range(len(text), start_idx, -1):
            if text[end_idx - 1] == '}':
                try:
                    return json.loads(text[start_idx:end_idx])
                except json.JSONDecodeError:
                    continue
    raise json.JSONDecodeError("Could not extract valid JSON", text, 0)
```

### 2.4 Model Auto-Detection Probe

This runs at boot and replaces the need to hardcode model IDs. Call
`launch_startup_probe(loop=bot.loop)` in your `on_ready`:

```python
# In ai_client.py — module-level state:
best_json_model: Optional[str] = None
_json_models_ranked: List[str] = []
_json_probe_complete: bool = False

async def probe_openrouter_json_models(key=None, timeout_s=120.0):
    """Discovers every live :free model and ranks by JSON reliability."""
    # 1. Fetch OpenRouter catalog, filter to :free
    # 2. Send each model: 'Output ONLY: {"status":"ok","ver":1}'
    # 3. Tier 1 = valid JSON with expected keys
    #    Tier 2 = response contains '{' but parse failed
    #    Tier 3 = live but no JSON shape at all
    # 4. Rank within tiers by context length (biggest first)
    # All network I/O runs on a thread — never blocks the event loop.
    ...

def launch_startup_probe(loop=None):
    """Schedule the probe in the running event loop. Idempotent."""
    ...
```

**What this gives you:** `get_unified_ai_response()` automatically prepends the ranked
Tier-1 models before its hardcoded fallback list. If `model_override` is set, it stays
at position 0 — explicit overrides always win.

---

## ◇ Step 3 — The Server Designer (Full-Server + Roles)

This generates 6 categories, ~30 channels, and **5 themed roles**. After the LLM
responds, a rich preview is shown with Approve/Cancel buttons — nothing is built until
the admin clicks Approve.

### 3.1 The Modal (with preview)

```python
import discord
from discord import ui, TextStyle, ButtonStyle, Interaction
import json

class AIServerSetupModal(ui.Modal, title="AI Dynamic Server Designer"):
    theme_input: ui.TextInput = ui.TextInput(
        label="What is the theme of the server?",
        placeholder="e.g., The Simpsons, Vaporwave, Cyberpunk...",
        style=TextStyle.short,
        required=True,
        max_length=100
    )

    style_input: ui.TextInput = ui.TextInput(
        label="Extra instructions / Tone (Optional)",
        placeholder="e.g., Make channel names funny, use lots of emojis...",
        style=TextStyle.paragraph,
        required=False,
        max_length=300
    )

    async def on_submit(self, interaction: Interaction) -> None:
        if not OPENROUTER_API_KEY:
            await interaction.response.send_message(
                "❌ Missing OpenRouter API key. Check `.env`.", ephemeral=True
            )
            return

        await interaction.response.defer(ephemeral=True, thinking=True)
        theme = self.theme_input.value
        style = self.style_input.value or "Standard, clean, and thematic."

        try:
            raw = await self.generate_ai_layout(theme, style)
            server_data = extract_and_load_json(raw)
        except json.JSONDecodeError:
            await interaction.followup.send(
                "❌ The AI failed to output valid JSON. Try again.", ephemeral=True
            )
            return
        except Exception as e:
            await interaction.followup.send(f"❌ API error: {e}", ephemeral=True)
            return

        # ── Build the rich preview ──
        categories = server_data.get("categories", [])
        roles = server_data.get("roles", [])
        total_channels = sum(len(c.get("channels", [])) for c in categories)

        lines = [f"**🧠 AI Preview — \"{theme}\"**\n"]
        lines.append(
            f"📁 **{len(categories)} categories** · "
            f"💬🔊 **{total_channels} channels** · "
            f"🏷️ **{len(roles)} roles**\n"
        )

        if roles:
            lines.append("**Roles:**")
            for r in roles:
                hoist = " 📌" if r.get("hoist") else ""
                color = f" `#{r.get('color', 'default')}`" if r.get("color", "default") != "default" else ""
                lines.append(f"  ▸ {r['name']}{hoist}{color}")
            lines.append("")

        for cat in categories:
            chans = cat.get("channels", [])
            txt = sum(1 for c in chans if c.get("type") == "text")
            vc = sum(1 for c in chans if c.get("type") == "voice")
            lines.append(f"▸ {cat['name']}  *(💬{txt} 🔊{vc})*")

        json_preview = json.dumps(server_data, indent=2, ensure_ascii=False)
        if len(json_preview) > 1800:
            json_preview = json_preview[:1800] + "\n\n... *(truncated)*"
        lines.append(f"\n```json\n{json_preview}\n```")

        view = AIDesignConfirmView(
            server_data=server_data, theme=theme,
            guild=interaction.guild, is_full_server=True
        )
        await interaction.followup.send("\n".join(lines), view=view, ephemeral=True)
```

### 3.2 The Prompt (with Roles)

```python
    async def generate_ai_layout(self, theme: str, style: str) -> str:
        system_prompt = (
            "You are an expert Discord community architect. Design a fully customized "
            f"Discord server for: '{theme}'.\n"
            f"Tone preferences: {style}\n\n"
            "Output ONLY raw JSON. No markdown fences, no preamble.\n\n"

            # ── 6 categories ──
            "CRITICAL ARCHITECTURE RULE (6 CATEGORIES):\n"
            "1. ENTRANCE (4 text: Verification, Roles, Introductions, Announcements)\n"
            "2. MAIN (6 text: General, Offtopic, Memes, Music, Media, Bot Spam)\n"
            "3. VOICE (4 voice: VC 1, VC 2, VC 3, AFK)\n"
            "4. SPECIAL INTEREST (5 text: deep sub-topics of the Theme)\n"
            "5. GAMES/FUN (3 text + 1 Game VC)\n"
            "6. STAFF (2 text + 1 Staff VC)\n\n"

            # ── 5 roles ──
            "CRITICAL ROLES RULE (5 ROLES):\n"
            "  • 1 Admin/Mod — hoisted, all-caps with crown/shield emoji\n"
            "  • 1 identity role — color-only, non-hoisted, matching hex\n"
            "  • 3 fun/member roles — color-only, non-hoisted\n"
            '  Each: {"name": "...", "color": "FF5500", "hoist": true/false, "mentionable": false}\n'
            '  "color": hex without #, or "default" for no color\n\n'

            # ── Aesthetics ──
            "CRITICAL AESTHETIC RULES:\n"
            "1. Categories: UPPERCASE in creative brackets with emoji (【 💬 HUB 】)\n"
            "2. Text channels: '│' + emoji + '・' + name (│💬・general-chat)\n"
            "3. Voice channels: sound emoji + '・' + name (🔊・Chill Lounge)\n"
            "4. Unicode fonts (𝖌𝖔𝖙𝖍𝖎𝖈, 𝚖𝚘𝚗𝚘𝚜𝚙𝚊𝚌𝚎) encouraged in category names.\n\n"

            # ── JSON contract ──
            "Output exactly:\n"
            "{\n"
            '  "roles": [ ... 5 items ... ],\n'
            '  "categories": [\n'
            '    {"name": "...", "channels": [\n'
            '      {"name": "│💬・name", "type": "text", "topic": "desc"},\n'
            '      {"name": "🔊・name", "type": "voice", "topic": ""}\n'
            "    ]}\n"
            "  ]\n"
            "}"
        )

        from ai_client import get_unified_ai_response
        return await get_unified_ai_response(
            messages=[
                {"role": "system", "content": system_prompt +
                    "\nIMPORTANT: Start with '{' directly. No explanations."},
                {"role": "user", "content": f"Build the 6-category server for: {theme}"}
            ],
            max_tokens=3000
            # No model_override — uses auto-detected best model from probe
        )
```

### 3.3 The Confirm View (shared by both modals)

```python
class AIDesignConfirmView(ui.View):
    """Preview with Approve & Cancel. Builds nothing until approve is clicked."""

    def __init__(self, server_data: dict, theme: str,
                 guild: discord.Guild, is_full_server: bool = True):
        super().__init__(timeout=300)  # 5 minutes to decide
        self.server_data = server_data
        self.theme = theme
        self.guild = guild
        self.is_full_server = is_full_server

    @ui.button(label="Approve & Build", style=ButtonStyle.success, emoji="✅")
    async def approve(self, interaction: Interaction, button: ui.Button):
        for item in self.children:
            item.disabled = True
        await interaction.response.edit_message(view=self)
        if self.is_full_server:
            await self._build_full_server(interaction)
        else:
            await self._build_category(interaction)

    @ui.button(label="Cancel", style=ButtonStyle.danger, emoji="❌")
    async def cancel(self, interaction: Interaction, button: ui.Button):
        for item in self.children:
            item.disabled = True
        await interaction.response.edit_message(
            content="🚫 **AI design cancelled.** No channels or roles were created.",
            view=self
        )

    async def _build_full_server(self, interaction: Interaction):
        # 1. Roles first (appear above channels in member list)
        for role_data in self.server_data.get("roles", []):
            try:
                color = discord.Color.default()
                hex_str = role_data.get("color", "default")
                if hex_str and hex_str != "default":
                    try:
                        color = discord.Color(int(hex_str.strip("#"), 16))
                    except (ValueError, TypeError):
                        pass
                await self.guild.create_role(
                    name=role_data["name"], color=color,
                    hoist=role_data.get("hoist", False),
                    mentionable=role_data.get("mentionable", False),
                    reason=f"AI Designer — {self.theme}"
                )
            except Exception as e:
                print(f"Role creation failed for '{role_data.get('name')}': {e}")

        # 2. Categories and channels
        for cat_data in self.server_data.get("categories", []):
            category = await self.guild.create_category(name=cat_data["name"])
            for chan_data in cat_data.get("channels", []):
                if chan_data["type"] == "text":
                    await self.guild.create_text_channel(
                        name=chan_data["name"], category=category,
                        topic=chan_data.get("topic", "")
                    )
                elif chan_data["type"] == "voice":
                    await self.guild.create_voice_channel(
                        name=chan_data["name"], category=category
                    )

        await interaction.followup.send(
            f"✅ **AI Server setup complete!** Enjoy '{self.theme}'!", ephemeral=True
        )

    async def _build_category(self, interaction: Interaction):
        # Roles
        for role_data in self.server_data.get("roles", []):
            try:
                color = discord.Color.default()
                hex_str = role_data.get("color", "default")
                if hex_str and hex_str != "default":
                    try:
                        color = discord.Color(int(hex_str.strip("#"), 16))
                    except (ValueError, TypeError):
                        pass
                await self.guild.create_role(
                    name=role_data["name"], color=color,
                    hoist=role_data.get("hoist", False),
                    mentionable=role_data.get("mentionable", False),
                    reason=f"AI Designer — {self.theme}"
                )
            except Exception as e:
                print(f"Role creation failed for '{role_data.get('name')}': {e}")

        # Category + channels
        cat_info = self.server_data["category"]
        category = await self.guild.create_category(name=cat_info["name"])
        for chan_data in cat_info.get("channels", []):
            if chan_data["type"] == "text":
                await self.guild.create_text_channel(
                    name=chan_data["name"], category=category,
                    topic=chan_data.get("topic", "")
                )
            elif chan_data["type"] == "voice":
                await self.guild.create_voice_channel(
                    name=chan_data["name"], category=category
                )

        await interaction.followup.send("✅ **Category built!**", ephemeral=True)
```

> **Key design decisions:**
>
> - **Roles are created before channels.** Discord lists roles higher in the sidebar
>   when they're created first. Each role is wrapped in a try/except so one bad role
>   doesn't block the rest of the build.
> - **Preview is mandatory now.** The old flow (generate → build immediately) has been
>   replaced by the `AIDesignConfirmView` pattern. The admin sees a human-readable
>   summary plus the raw JSON, and must click Approve.
> - **No `model_override` needed.** The auto-detection probe ranks JSON-capable models
>   at boot. If you want to pin a specific model (e.g. during testing), pass
>   `model_override="meta-llama/llama-3.3-70b-instruct:free"` — it still works.

---

## ◇ Step 4 — The Category Designer (Single Category + Roles)

Same pattern — generate, preview, approve. Generates 1 category with 3–6 channels and
**2-4 themed roles**.

```python
class AICategorySetupModal(ui.Modal, title="AI Dynamic Category Builder"):
    theme_input: ui.TextInput = ui.TextInput(
        label="What is the theme of this category?",
        placeholder="e.g., A competitive esports wing, A lo-fi study corner...",
        style=TextStyle.paragraph, required=True, max_length=200
    )

    async def on_submit(self, interaction: Interaction) -> None:
        if not OPENROUTER_API_KEY:
            await interaction.response.send_message(
                "❌ Missing OpenRouter API key.", ephemeral=True
            )
            return

        await interaction.response.defer(ephemeral=True, thinking=True)
        theme = self.theme_input.value

        try:
            raw = await self.generate_ai_category(theme)
            cat_data = extract_and_load_json(raw)
        except json.JSONDecodeError:
            await interaction.followup.send(
                "❌ AI failed to output valid JSON.", ephemeral=True
            )
            return
        except Exception as e:
            await interaction.followup.send(f"❌ API error: {e}", ephemeral=True)
            return

        # ── Preview ──
        cat_info = cat_data.get("category", {})
        roles = cat_data.get("roles", [])
        if not cat_info:
            await interaction.followup.send("❌ Bad AI response.", ephemeral=True)
            return

        channels = cat_info.get("channels", [])
        txt = sum(1 for c in channels if c.get("type") == "text")
        vc = sum(1 for c in channels if c.get("type") == "voice")

        lines = [f"**🧠 AI Preview — \"{theme}\"**\n"]
        lines.append(
            f"📁 **1 category** · 💬🔊 **{len(channels)} channels** "
            f"({txt} 💬 {vc} 🔊) · 🏷️ **{len(roles)} roles**\n"
        )
        if roles:
            lines.append("**Roles:**")
            for r in roles:
                color = f" `#{r.get('color')}`" if r.get("color", "default") != "default" else ""
                lines.append(f"  ▸ {r['name']}{color}")
            lines.append("")
        lines.append(f"▸ {cat_info['name']}")

        json_preview = json.dumps(cat_data, indent=2, ensure_ascii=False)
        if len(json_preview) > 1800:
            json_preview = json_preview[:1800] + "\n\n... *(truncated)*"
        lines.append(f"\n```json\n{json_preview}\n```")

        view = AIDesignConfirmView(
            server_data=cat_data, theme=theme,
            guild=interaction.guild, is_full_server=False
        )
        await interaction.followup.send("\n".join(lines), view=view, ephemeral=True)

    async def generate_ai_category(self, theme: str) -> str:
        system_prompt = (
            f"Design ONE Discord category for: '{theme}'.\n"
            "Output ONLY raw JSON. 3-6 channels, mix of text & voice.\n\n"
            "ROLES: 2-4 themed roles complementing this category.\n"
            '  Each: {"name": "...", "color": "FF5500", "hoist": false, "mentionable": false}\n\n'
            "AESTHETICS:\n"
            "1. Category: UPPERCASE, brackets, emoji (【 🎮 RANKED 】)\n"
            "2. Text: '│' + emoji + '・' + name (│💬・chat)\n"
            "3. Voice: sound emoji + '・' + name (🔊・Lobby)\n\n"
            "JSON:\n"
            "{\n"
            '  "roles": [ ... ],\n'
            '  "category": {\n'
            '    "name": "...",\n'
            '    "channels": [\n'
            '      {"name": "│💬・name", "type": "text", "topic": "..."},\n'
            '      {"name": "🔊・name", "type": "voice", "topic": ""}\n'
            "    ]\n"
            "  }\n"
            "}"
        )
        from ai_client import get_unified_ai_response
        return await get_unified_ai_response(
            messages=[
                {"role": "system", "content": system_prompt +
                    "\nIMPORTANT: Start with '{' directly."},
                {"role": "user", "content": f"Build a category for: {theme}"}
            ],
            max_tokens=3000
        )
```

---

## ◇ Step 5 — Wiring the Commands

### Option A: Embedded in a `ServerSetupPanelView` (as in the reference bot)

```python
class ServerSetupPanelView(ui.View):
    def __init__(self, cog):
        super().__init__(timeout=None)

    @ui.button(label="AI Server Setup", style=ButtonStyle.secondary, emoji="🤖")
    async def ai_server(self, interaction: Interaction, button: ui.Button):
        await interaction.response.send_modal(AIServerSetupModal())

    @ui.button(label="AI Category Setup", style=ButtonStyle.secondary, emoji="🧩")
    async def ai_cat(self, interaction: Interaction, button: ui.Button):
        await interaction.response.send_modal(AICategorySetupModal())
```

### Option B: Standalone Slash Commands

```python
@bot.tree.command(name="ai_server_design")
@app_commands.checks.has_permissions(administrator=True)
async def ai_server_design(interaction: Interaction):
    await interaction.response.send_modal(AIServerSetupModal())

@bot.tree.command(name="ai_category_design")
@app_commands.checks.has_permissions(administrator=True)
async def ai_category_design(interaction: Interaction):
    await interaction.response.send_modal(AICategorySetupModal())
```

> **Permission gating is critical.** These modals create channels and roles — they
> should be `@administrator`-only or equivalent.

---

## ◇ Step 6 — Model Auto-Detection (Replaces Hardcoding)

The old approach: hardcode `model_override="meta-llama/llama-3.3-70b-instruct:free"` in
every modal, then update it manually when that model goes offline.

The new approach: a boot-time probe that discovers and ranks every live `:free` model,
so `get_unified_ai_response()` always picks the best one automatically.

### 6.1 How the probe works

```
Boot → on_ready → launch_startup_probe(loop=bot.loop)
                         │
                         ▼
              probe_openrouter_json_models()
                         │
              ┌──────────┴──────────┐
              │  1. Fetch catalog   │  GET /api/v1/models
              │     → filter :free  │
              └──────────┬──────────┘
                         │
              ┌──────────┴──────────┐
              │  2. Test each model │  "Output ONLY: {\"status\":\"ok\"}"
              │     with JSON probe │
              └──────────┬──────────┘
                         │
              ┌──────────┴──────────┐
              │  3. Classify:       │
              │  Tier 1 → valid JSON│
              │  Tier 2 → contains {│
              │  Tier 3 → live, no {│
              │  Dead   → error     │
              └──────────┬──────────┘
                         │
              set best_json_model = ranked[0]
              set _json_models_ranked = ranked
              set _json_probe_complete = True
```

### 6.2 Wiring it in

In your `on_ready`:

```python
from ai_client import launch_startup_probe
launch_startup_probe(loop=bot.loop)
```

That's it. The probe runs in the background, never blocks the event loop, and is
idempotent — calling it multiple times is a no-op.

### 6.3 How get_unified_ai_response uses it

The OpenRouter fallback list is now built like this:

```python
if _json_models_ranked:
    or_models = list(_json_models_ranked)  # Tier-1 first, then Tier-2, Tier-3
    # Append hardcoded fallbacks at the tail
    for m in ["meta-llama/llama-3.3-70b-instruct:free",
              "meta-llama/llama-3.2-3b-instruct:free", "openrouter/free"]:
        if m not in or_models:
            or_models.append(m)
else:
    or_models = [hardcoded_fallback_list]

# model_override always wins — moved to position 0
if model_override and model_override not in or_models:
    or_models.insert(0, model_override)
```

**Result:** if the probe found 4 Tier-1 models, those 4 are tried first (biggest context
→ smallest), then the hardcoded fallbacks. If the probe hasn't completed yet (still
running), the old hardcoded list is used.

### 6.4 Exposing it to admins

Consider adding a slash command so admins can see the probe results:

```python
@bot.tree.command(name="ai_probe_status")
async def ai_probe_status(interaction: Interaction):
    from ai_client import _json_models_ranked, _json_probe_complete, _json_probe_error

    if not _json_probe_complete:
        return await interaction.response.send_message("⏳ Probe still running...", ephemeral=True)
    if _json_probe_error:
        return await interaction.response.send_message(f"❌ {_json_probe_error}", ephemeral=True)

    lines = [f"**🔍 Live :free models ({len(_json_models_ranked)} total)**\n"]
    for i, m in enumerate(_json_models_ranked[:15], 1):
        marker = "🏆" if i == 1 else f"{i}."
        lines.append(f"{marker} `{m}`")
    await interaction.response.send_message("\n".join(lines), ephemeral=True)
```

---

## ◇ Customising the Output

### Changing the number of categories or roles

Edit the `CRITICAL ARCHITECTURE RULE` block in the server prompt. Add/remove numbered
entries. **Keep the number fixed** — "generate 4-6 categories" makes the LLM oscillate.

### Changing the visual style

The `│💬・channel-name` convention lives in the `CRITICAL AESTHETIC RULES` block.
Replace the prefix pattern with your own — keep examples explicit.

### Pinning a specific model (escape hatch)

Pass `model_override="<model-id>"` to `get_unified_ai_response()`. This always wins over
the auto-detection probe. Useful for testing or when you know a specific model is the
right tool for the job.

### Adding a timeout to the preview

The `AIDesignConfirmView` already has a 5-minute timeout (`timeout=300`). After that,
Discord disables the buttons. To notify the admin on expiry, override `on_timeout`:

```python
async def on_timeout(self):
    # The view auto-disables buttons on timeout, but you can
    # send a followup or edit the message here.
    pass
```

---

## ◇ Troubleshooting

| Symptom | Likely Cause | Fix |
|---|---|---|
| "Missing OpenRouter API key" | `.env` not loaded or variable name wrong | Verify `load_dotenv(override=True)`; check var name matches |
| "AI failed to output valid JSON" | Model wrapped JSON or dropped keys | `extract_and_load_json` handles fences; if it persists the probe probably downgraded — pin a larger model via `model_override` |
| Preview shows 0 roles | Model ignored the roles rule | Increase `max_tokens` or pin to a larger model; the roles rule is at the end of the prompt and can be truncated |
| Channels + roles created but wrong names | Model ignored formatting rules | Increase `max_tokens`; pin a more capable model |
| Rate-limited mid-creation | Discord rate limits | Insert `await asyncio.sleep(0.5)` between `create_*` calls |
| All providers fail | API keys expired or quota gone | `get_unified_ai_response` returns `None` — check quotas |
| Probe errors at boot | OpenRouter catalog fetch failed | The probe sets `_json_probe_error`; the chain falls back to hardcoded models — check `/ai_probe_status` |
| Role creation fails silently | Color hex parse failure or permission error | Roles wrap individual creation in try/except with print logging — check console |

---

## ◇ Full File Checklist

| File / Block | What It Is | Required? |
|---|---|---|
| `ai_client.py` | Multi-provider LLM client with fallback **and model auto-detection probe** | ✅ Yes |
| `.env` entries | OpenRouter key + optional provider keys | ✅ Yes |
| `AIServerSetupModal` class | Full-server designer with preview + 5 roles | For full-server generation |
| `AICategorySetupModal` class | Category designer with preview + 2-4 roles | For per-category generation |
| `AIDesignConfirmView` class | Shared approve/cancel preview with role + channel build logic | ✅ Yes — used by both modals |
| `generate_ai_layout()` method | The prompt + API call for full servers | ✅ Yes |
| `generate_ai_category()` method | The prompt + API call for categories | ✅ Yes |
| `launch_startup_probe()` call in `on_ready` | Boot-time model auto-detection | ✅ Recommended |
| Button or slash command | Entry point for each modal | ✅ Yes |
| `pip install openai python-dotenv google-genai` | Python dependencies | ✅ Yes |

---

## ◇ Credits

This pattern was developed and battle-tested in the
[Fallback Discord Bot](https://github.com/NousResearch/hermes-agent), where it generates
dozens of themed servers weekly against free-tier OpenRouter models.

The model auto-detection probe (`probe_openrouter_json_models`) was designed to eliminate
the weekly chore of updating hardcoded model IDs as free endpoints come and go. It
relies on the same JSON-generation evaluation used by the server designer itself — the
models that pass Tier 1 are the ones that reliably produce buildable Discord layouts.

The `ai_client.py` fallback chain follows the constraints described in
[SETUP.agent.md](SETUP.agent.md) — a separate provisioning runbook for configuring
resilient free-model pipelines.

> *"because one 429 shouldn't kill the AI."*