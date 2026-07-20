"""
Unified LLM client. Supports switching provider via LLM_PROVIDER in config.py:
- "huggingface" (default) -> calls HF Inference Providers (via huggingface_hub)
- "groq"                  -> Groq's OpenAI-compatible API (fast, generous free tier)
- "openai"                -> OpenAI Chat Completions
- "gemini"                -> Google Gemini

The HF Inference Providers system auto-routes to the best available backend.
Use provider="auto" for automatic selection, or pin a specific one.
"""
from backend.config import settings


SYSTEM_PROMPT_TEMPLATE = """You are {agent_name}, a specialized customer support agent for
TechMart Electronics. Use ONLY the provided context to answer. If the answer
is not in the context, politely say you will escalate the issue to a human
agent. Be concise, professional, and empathetic.

Context:
{context}
"""


def _call_huggingface(prompt: str, system_prompt: str) -> str:
    from huggingface_hub import InferenceClient

    client = InferenceClient(provider="auto", api_key=settings.HUGGINGFACE_API_KEY)
    completion = client.chat_completion(
        model=settings.HF_LLM_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
        max_tokens=300,
    )
    return completion.choices[0].message.content.strip()


def _call_groq(prompt: str, system_prompt: str) -> str:
    """Groq exposes an OpenAI-compatible API, so we reuse the openai SDK
    pointed at Groq's base URL. Free tier, no gating, fast responses."""
    from openai import OpenAI
    client = OpenAI(api_key=settings.GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")
    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
        max_tokens=300,
    )
    return completion.choices[0].message.content.strip()


def _call_openai(prompt: str, system_prompt: str) -> str:
    from openai import OpenAI
    client = OpenAI(api_key=settings.OPENAI_API_KEY)
    completion = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
        max_tokens=300,
    )
    return completion.choices[0].message.content.strip()


def _call_gemini(prompt: str, system_prompt: str) -> str:
    import google.generativeai as genai
    genai.configure(api_key=settings.GEMINI_API_KEY)
    model = genai.GenerativeModel("gemini-1.5-flash", system_instruction=system_prompt)
    response = model.generate_content(prompt)
    return response.text.strip()


def _fallback_extractive_answer(agent_name: str, context: str) -> str:
    """Used only if the LLM call fails (e.g. no API key configured yet).
    Produces a clean, deduplicated, human-readable summary straight from the
    retrieved knowledge-base chunks instead of dumping raw overlapping text."""
    if not context or context.strip() == "No relevant context found.":
        return (
            f"I couldn't find anything relevant to that in our knowledge base. "
            f"I'll flag this for a human support agent to follow up with you directly."
        )

    seen_sources = set()
    bullets = []
    for block in context.split("\n\n"):
        if "]" not in block:
            continue
        source, text = block.split("]", 1)
        source = source.strip("[")
        text = " ".join(text.strip().split())
        if source in seen_sources or not text:
            continue
        seen_sources.add(source)
        snippet = text[:260]
        if len(text) > 260:
            snippet = snippet.rsplit(" ", 1)[0] + "…"
        bullets.append(f"• {snippet}")
        if len(bullets) >= 3:
            break

    bullet_text = "\n".join(bullets)
    return (
        f"Here's what I found in our documentation that should help:\n\n{bullet_text}\n\n"
        f"(This is a direct knowledge-base excerpt — connect a working LLM provider "
        f"in .env for a fully conversational answer. See README → 'Troubleshooting: "
        f"LLM responses look raw / unpolished'.)"
    )


def generate_response(agent_name: str, context: str, user_message: str) -> str:
    system_prompt = SYSTEM_PROMPT_TEMPLATE.format(agent_name=agent_name, context=context or "No relevant context found.")
    try:
        if settings.LLM_PROVIDER == "openai":
            return _call_openai(user_message, system_prompt)
        elif settings.LLM_PROVIDER == "gemini":
            return _call_gemini(user_message, system_prompt)
        elif settings.LLM_PROVIDER == "groq":
            return _call_groq(user_message, system_prompt)
        else:
            return _call_huggingface(user_message, system_prompt)
    except Exception:
        # Graceful fallback so the demo never crashes if no API key is configured yet
        return _fallback_extractive_answer(agent_name, context)