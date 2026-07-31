"""
Featherless AI Client
OpenAI-compatible client routing through https://api.featherless.ai/v1
"""
import os
import json
import logging
from typing import List, Dict, Any
from openai import OpenAI

logger = logging.getLogger(__name__)

FEATHERLESS_API_KEY = os.environ.get("FEATHERLESS_API_KEY", "")
# Use a fast 7B model — 72B is too slow for real-time use
FEATHERLESS_MODEL = os.environ.get("FEATHERLESS_MODEL", "Qwen/Qwen2.5-7B-Instruct")

def _get_client() -> OpenAI:
    import httpx
    return OpenAI(
        base_url="https://api.featherless.ai/v1",
        api_key=FEATHERLESS_API_KEY,
        timeout=25.0,  # hard 25-second timeout per request
    )


def featherless_chat(system_prompt: str, user_prompt: str) -> str:
    """Simple synchronous text completion via Featherless AI."""
    client = _get_client()
    response = client.chat.completions.create(
        model=FEATHERLESS_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.3,
    )
    return response.choices[0].message.content


def featherless_json(system_prompt: str, user_prompt: str) -> str:
    """
    Requests a JSON response from Featherless AI.
    Returns raw JSON string. Caller must parse and validate.
    """
    client = _get_client()
    response = client.chat.completions.create(
        model=FEATHERLESS_MODEL,
        messages=[
            {"role": "system", "content": system_prompt + "\n\nYou MUST respond with ONLY valid JSON. No markdown, no explanation."},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
        response_format={"type": "json_object"},
    )
    content = response.choices[0].message.content
    if content:
        content = content.strip()
        if content.startswith("```json"):
            content = content[7:]
        elif content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()
    return content


async def featherless_json_async(system_prompt: str, user_prompt: str) -> str:
    """
    Async wrapper – runs featherless_json in a thread pool to avoid blocking.
    """
    import asyncio
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, featherless_json, system_prompt, user_prompt)
