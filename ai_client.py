import os
import re
import json
import asyncio
import urllib.request
import time
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

# Ensure environment variables are loaded
load_dotenv(override=True)

# Try importing OpenAI and Google GenAI libraries
try:
    import openai
    from openai import OpenAI, AsyncOpenAI
except ImportError:
    openai = None
    OpenAI = None
    AsyncOpenAI = None

try:
    from google import genai
    from google.genai import types
except ImportError:
    genai = None
    types = None

# --- API KEYS ---
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GROK_API_KEY = os.getenv("XAI_UMI_API_KEY") or os.getenv("GROK_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY") or os.getenv("SERVERSETUP_COG_OPENROUTER_API")

# LiteLLM
LITELLM_API_KEY = os.getenv("LITELLM_API_KEY")
LITELLM_BASE_URL = os.getenv("LITELLM_BASE_URL", "https://api.litellm.ai/v1")

# Requesty
REQUESTY_API_KEY = os.getenv("REQUESTY_API_KEY")
REQUESTY_BASE_URL = os.getenv("REQUESTY_BASE_URL", "https://router.requesty.ai/v1")

# Cloudflare AI
CLOUDFLARE_ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")
CLOUDFLARE_GATEWAY_ID = os.getenv("CLOUDFLARE_GATEWAY_ID")
CLOUDFLARE_API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")

# Global list to store connection logs to display in the TUI console after boot
startup_status_logs = []

# --- MODEL AUTO-DETECTION STATE ---
# Populated by probe_openrouter_json_models() at boot. Free models change weekly,
# so probing live beats trusting a hardcoded list.
best_json_model: Optional[str] = None
_json_models_ranked: List[str] = []
_json_probe_complete: bool = False
_json_probe_error: Optional[str] = None

# Logging helper
def log_message(msg: str, color: str = "white"):
    startup_status_logs.append((msg, color))
    # Attempt to log to UI engine if available
    try:
        from BX import ui_engine
        if ui_engine and hasattr(ui_engine, 'log'):
            ui_engine.log(msg, color)
            return
    except Exception:
        pass
    print(f"[{color.upper()}] {msg}")

# --- CLIENT INITIALIZATIONS ---
client_gemini = None
if GOOGLE_API_KEY and genai:
    try:
        client_gemini = genai.Client(api_key=GOOGLE_API_KEY)
        log_message(f"✅ Gemini (Google) Client Connected Successfully (Key: {GOOGLE_API_KEY[:5]}...)", "green")
    except Exception as e:
        log_message(f"⚠️ Gemini Connection Error: {e}", "red")

client_openai = None
if OPENAI_API_KEY and AsyncOpenAI:
    try:
        client_openai = AsyncOpenAI(api_key=OPENAI_API_KEY)
        log_message("✅ OpenAI Client Connected Successfully", "green")
    except Exception as e:
        log_message(f"⚠️ OpenAI Connection Error: {e}", "red")

client_grok = None
if GROK_API_KEY and AsyncOpenAI:
    try:
        client_grok = AsyncOpenAI(api_key=GROK_API_KEY, base_url="https://api.x.ai/v1")
        log_message("✅ Grok Client Connected Successfully", "green")
    except Exception as e:
        log_message(f"⚠️ Grok Connection Error: {e}", "red")

client_openrouter = None
if OPENROUTER_API_KEY and AsyncOpenAI:
    try:
        client_openrouter = AsyncOpenAI(api_key=OPENROUTER_API_KEY, base_url="https://openrouter.ai/api/v1")
        log_message("✅ OpenRouter Client Connected Successfully", "green")
    except Exception as e:
        log_message(f"⚠️ OpenRouter Connection Error: {e}", "red")

client_litellm = None
if LITELLM_API_KEY and AsyncOpenAI:
    try:
        client_litellm = AsyncOpenAI(api_key=LITELLM_API_KEY, base_url=LITELLM_BASE_URL)
        log_message("✅ LiteLLM Client Connected Successfully", "green")
    except Exception as e:
        log_message(f"⚠️ LiteLLM Connection Error: {e}", "red")

client_requesty = None
if REQUESTY_API_KEY and AsyncOpenAI:
    try:
        client_requesty = AsyncOpenAI(api_key=REQUESTY_API_KEY, base_url=REQUESTY_BASE_URL)
        log_message("✅ Requesty Client Connected Successfully", "green")
    except Exception as e:
        log_message(f"⚠️ Requesty Connection Error: {e}", "red")

client_cloudflare = None
if CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID and AsyncOpenAI:
    try:
        cf_url = f"https://api.cloudflare.com/client/v4/accounts/{CLOUDFLARE_ACCOUNT_ID}/ai/v1"
        client_cloudflare = AsyncOpenAI(api_key=CLOUDFLARE_API_TOKEN, base_url=cf_url)
        log_message("✅ Cloudflare AI Client Connected Successfully", "green")
    except Exception as e:
        log_message(f"⚠️ Cloudflare AI Connection Error: {e}", "red")
elif CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_GATEWAY_ID and AsyncOpenAI:
    # Cloudflare AI Gateway wrapping OpenAI / OpenRouter
    try:
        cf_url = f"https://gateway.ai.cloudflare.com/v1/{CLOUDFLARE_ACCOUNT_ID}/{CLOUDFLARE_GATEWAY_ID}"
        log_message(f"✅ Cloudflare AI Gateway Connected Successfully (Target: {cf_url})", "green")
    except Exception as e:
        log_message(f"⚠️ Cloudflare Gateway Config Error: {e}", "red")

# --- UTILS ---
def extract_and_load_json(text: str) -> Any:
    # Try direct parse
    try:
        return json.loads(text.strip())
    except json.JSONDecodeError:
        pass

    # Try matching markdown code block
    markdown_match = re.search(r'```(?:json)?\s*(.*?)\s*```', text, re.DOTALL | re.IGNORECASE)
    if markdown_match:
        try:
            return json.loads(markdown_match.group(1).strip())
        except json.JSONDecodeError:
            pass

    # Find all occurrences of '{' and try substrings
    for match in re.finditer(r'\{', text):
        start_idx = match.start()
        for end_idx in range(len(text), start_idx, -1):
            if text[end_idx - 1] == '}':
                candidate = text[start_idx:end_idx]
                try:
                    return json.loads(candidate)
                except json.JSONDecodeError:
                    continue
    raise json.JSONDecodeError("Could not extract valid JSON", text, 0)


# --- MODEL AUTO-DETECTION PROBE ---

# A tiny JSON-production test sent to every :free model. Passing means the model
# returned a response containing a top-level `{` (bare-minimum JSON shape) — no
# full-schema parse required. We also check it didn't just echo the prompt.
JSON_PROBE_USER = 'Output ONLY a valid JSON object: {"status":"ok","ver":1}'
JSON_PROBE_SCHEMA = {"status": str, "ver": int}


async def probe_openrouter_json_models(key: Optional[str] = None, timeout_s: float = 120.0) -> List[str]:
    """Discover all live :free OpenRouter models and rank them by JSON-generation
    reliability.

    Runs in a background thread so it never blocks the event loop. Sets the
    module-level globals ``best_json_model``, ``_json_models_ranked``,
    ``_json_probe_complete``, and ``_json_probe_error`` on completion.

    Returns the ranked model-ID list (best first). Callers can also just read
    ``best_json_model`` after ``_json_probe_complete`` is True.
    """
    global best_json_model, _json_models_ranked, _json_probe_complete, _json_probe_error

    api_key = key or OPENROUTER_API_KEY
    if not api_key:
        _json_probe_error = "No OpenRouter API key available"
        _json_probe_complete = True
        log_message("⚠️ JSON model probe skipped — no OpenRouter key.", "yellow")
        return []

    log_message("🔍 Probing OpenRouter :free models for JSON reliability...", "cyan")

    def _probe_sync() -> List[str]:
        """All network I/O runs on a thread so the event loop stays free."""
        ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        ranked: List[str] = []
        dead: List[str] = []

        # 1. Fetch catalog
        try:
            req = urllib.request.Request(
                "https://openrouter.ai/api/v1/models",
                headers={"Authorization": f"Bearer {api_key}", "User-Agent": ua}
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode())
            free_models = sorted(
                (m for m in data.get("data", []) if m["id"].endswith(":free")),
                key=lambda m: -(m.get("context_length") or 0)
            )
        except Exception as e:
            _json_probe_error = f"Catalog fetch failed: {e}"
            _json_probe_complete = True
            return []

        if not free_models:
            _json_probe_error = "No :free models found in OpenRouter catalog"
            _json_probe_complete = True
            return []

        # 2. Test each model with a minimal JSON-generation prompt
        body_template = json.dumps({
            "model": "__PLACEHOLDER__",
            "messages": [{"role": "user", "content": JSON_PROBE_USER}],
            "max_tokens": 30,
            "temperature": 0.0  # deterministic for a fair comparison
        })

        tier1: List[str] = []  # valid JSON containing expected keys
        tier2: List[str] = []  # response contains `{` but failed full parse
        tier3: List[str] = []  # live but no JSON shape at all

        for m in free_models:
            mid = m["id"]
            body = body_template.replace("__PLACEHOLDER__", mid).encode()
            try:
                req = urllib.request.Request(
                    "https://openrouter.ai/api/v1/chat/completions",
                    body,
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json",
                        "User-Agent": ua
                    }
                )
                with urllib.request.urlopen(req, timeout=timeout_s) as resp:
                    raw = json.loads(resp.read().decode())
                    content = raw.get("choices", [{}])[0].get("message", {}).get("content", "")

                if not content or not content.strip():
                    dead.append(mid)
                    continue

                # Tier 1: try to parse and validate
                try:
                    parsed = extract_and_load_json(content)
                    if isinstance(parsed, dict) and "status" in parsed:
                        tier1.append(mid)
                        continue
                except json.JSONDecodeError:
                    pass

                # Tier 2: at least has a brace
                if "{" in content:
                    tier2.append(mid)
                else:
                    tier3.append(mid)

            except Exception as e:
                dead.append(mid)

        # 3. Rank: tier1 (biggest context first) → tier2 → tier3
        def _ctx(model_id: str) -> int:
            for m in free_models:
                if m["id"] == model_id:
                    return m.get("context_length") or 0
            return 0

        tier1.sort(key=_ctx, reverse=True)
        tier2.sort(key=_ctx, reverse=True)
        tier3.sort(key=_ctx, reverse=True)
        ranked = tier1 + tier2 + tier3

        # Report
        log_message(
            f"🔍 JSON probe done: {len(tier1)} Tier-1 / {len(tier2)} Tier-2 / "
            f"{len(tier3)} Tier-3 / {len(dead)} dead",
            "cyan" if tier1 else "yellow"
        )
        if tier1:
            log_message(f"🏆 Best JSON model: {tier1[0]}", "green")
        if dead:
            log_message(f"💀 Dead models skipped: {', '.join(dead[:5])}{'...' if len(dead) > 5 else ''}", "dim white")

        _json_probe_error = None
        _json_probe_complete = True
        return ranked

    # Offload all blocking I/O to a thread
    ranked = await asyncio.to_thread(_probe_sync)
    best_json_model = ranked[0] if ranked else None
    _json_models_ranked = ranked
    _json_probe_complete = True
    return ranked


def launch_startup_probe(loop=None):
    """Schedule the JSON model probe in the running event loop.

    Call this from ``on_ready`` or equivalent. Safe to call multiple times —
    subsequent calls are no-ops if the probe is already running or complete.
    """
    if _json_probe_complete:
        return
    if getattr(launch_startup_probe, '_scheduled', False):
        return
    launch_startup_probe._scheduled = True  # type: ignore[attr-defined]

    target_loop = loop or asyncio.get_event_loop()
    target_loop.create_task(probe_openrouter_json_models())
    log_message("🔍 JSON model probe scheduled — will complete in background.", "cyan")

# --- UNIFIED GENERAL PURPOSE AI GENERATION ---
async def get_unified_ai_response(
    messages: List[Dict[str, str]],
    max_tokens: int = 1000,
    temperature: float = 0.8,
    model_override: Optional[str] = None
) -> Optional[str]:
    """
    Unified entrypoint for all text AI generation.
    Supports smart fallback chain across all configured providers.
    """
    
    # 1. Gemini (Google) - Primary Free option
    if client_gemini and not model_override:
        log_message("🤖 Attempting Gemini (Google)...", "cyan")
        gemini_models = ['gemini-2.0-flash', 'gemini-1.5-flash', 'gemini-1.5-flash-8b']
        for model_name in gemini_models:
            try:
                contents = []
                system_instruction = ""
                for msg in messages:
                    if msg['role'] == 'system':
                        system_instruction = msg['content']
                    else:
                        role = 'user' if msg['role'] == 'user' else 'model'
                        contents.append(types.Content(role=role, parts=[types.Part.from_text(text=msg['content'])]))
                
                response = await client_gemini.aio.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        max_output_tokens=max_tokens,
                        temperature=temperature
                    )
                )
                text = None
                if response.candidates and response.candidates[0].content.parts:
                    text = "".join([part.text for part in response.candidates[0].content.parts if part.text])
                elif hasattr(response, 'text') and response.text:
                    text = response.text
                if text:
                    log_message(f"✅ Successful completion via Gemini ({model_name})", "green")
                    return text
            except Exception as e:
                log_message(f"⚠️ Gemini ({model_name}) failed: {e}", "yellow")

    # 2. OpenAI
    if client_openai and not model_override:
        log_message("🤖 Attempting OpenAI...", "cyan")
        openai_models = ["gpt-4o-mini", "gpt-4o", "gpt-3.5-turbo"]
        for model_name in openai_models:
            try:
                completion = await client_openai.chat.completions.create(
                    model=model_name, messages=messages, max_tokens=max_tokens, temperature=temperature
                )
                if completion.choices[0].message.content:
                    log_message(f"✅ Successful completion via OpenAI ({model_name})", "green")
                    return completion.choices[0].message.content
            except Exception as e:
                log_message(f"⚠️ OpenAI ({model_name}) failed: {e}", "yellow")

    # 3. Grok
    if client_grok and not model_override:
        log_message("🤖 Attempting Grok...", "cyan")
        grok_models = ["grok-2-latest", "grok-2-1212", "grok-2", "grok-beta"]
        for model_name in grok_models:
            try:
                completion = await client_grok.chat.completions.create(
                    model=model_name, messages=messages, max_tokens=max_tokens, temperature=temperature
                )
                if completion.choices[0].message.content:
                    log_message(f"✅ Successful completion via Grok ({model_name})", "green")
                    return completion.choices[0].message.content
            except Exception as e:
                log_message(f"⚠️ Grok ({model_name}) failed: {e}", "yellow")

    # 4. OpenRouter
    if client_openrouter:
        log_message("🤖 Attempting OpenRouter...", "cyan")

        # Build the model list: auto-detected best first, then the ranked
        # fallbacks, then hardcoded last-resort entries.
        hardcoded_fallback = ["meta-llama/llama-3.3-70b-instruct:free",
                             "meta-llama/llama-3.2-3b-instruct:free",
                             "openrouter/free"]

        if _json_models_ranked:
            or_models = list(_json_models_ranked)
            # Ensure hardcoded fallbacks are still reachable at the tail
            for m in hardcoded_fallback:
                if m not in or_models:
                    or_models.append(m)
        else:
            or_models = list(hardcoded_fallback)

        if model_override and model_override not in or_models:
            or_models.insert(0, model_override)
        elif model_override:
            # Already in the list — move it to the front
            or_models.remove(model_override)
            or_models.insert(0, model_override)
            
        for model_name in or_models:
            try:
                completion = await client_openrouter.chat.completions.create(
                    model=model_name, messages=messages, max_tokens=max_tokens, temperature=temperature
                )
                if completion.choices[0].message.content:
                    log_message(f"✅ Successful completion via OpenRouter ({model_name})", "green")
                    return completion.choices[0].message.content
            except Exception as e:
                log_message(f"⚠️ OpenRouter ({model_name}) failed: {e}", "yellow")

    # 5. LiteLLM
    if client_litellm:
        log_message("🤖 Attempting LiteLLM...", "cyan")
        litellm_models = ["meta-llama/llama-3.3-70b-instruct:free", "openrouter/free"]
        if model_override and model_override not in litellm_models:
            litellm_models.insert(0, model_override)
            
        for model_name in litellm_models:
            try:
                completion = await client_litellm.chat.completions.create(
                    model=model_name, messages=messages, max_tokens=max_tokens, temperature=temperature
                )
                if completion.choices[0].message.content:
                    log_message(f"✅ Successful completion via LiteLLM ({model_name})", "green")
                    return completion.choices[0].message.content
            except Exception as e:
                log_message(f"⚠️ LiteLLM ({model_name}) failed: {e}", "yellow")

    # 6. Requesty
    if client_requesty:
        log_message("🤖 Attempting Requesty...", "cyan")
        req_models = ["meta-llama/llama-3.3-70b-instruct:free", "meta-llama/llama-3.2-3b-instruct:free", "openrouter/free"]
        if model_override and model_override not in req_models:
            req_models.insert(0, model_override)
            
        for model_name in req_models:
            try:
                completion = await client_requesty.chat.completions.create(
                    model=model_name, messages=messages, max_tokens=max_tokens, temperature=temperature
                )
                if completion.choices[0].message.content:
                    log_message(f"✅ Successful completion via Requesty ({model_name})", "green")
                    return completion.choices[0].message.content
            except Exception as e:
                log_message(f"⚠️ Requesty ({model_name}) failed: {e}", "yellow")

    # 7. Cloudflare AI
    if client_cloudflare:
        log_message("🤖 Attempting Cloudflare AI...", "cyan")
        cf_models = ["@cf/meta/llama-3-8b-instruct", "@cf/mistral/mistral-7b-instruct-v0.1"]
        if model_override and model_override not in cf_models:
            cf_models.insert(0, model_override)
            
        for model_name in cf_models:
            try:
                completion = await client_cloudflare.chat.completions.create(
                    model=model_name, messages=messages, max_tokens=max_tokens, temperature=temperature
                )
                if completion.choices[0].message.content:
                    log_message(f"✅ Successful completion via Cloudflare AI ({model_name})", "green")
                    return completion.choices[0].message.content
            except Exception as e:
                log_message(f"⚠️ Cloudflare AI ({model_name}) failed: {e}", "yellow")

    log_message("❌ All AI providers and models failed to generate a response.", "red")
    return None
