import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
from app.services.ai.key_manager import key_manager

load_dotenv()

def generate_json_response(prompt: str, schema: type) -> str:
    """
    Calls the Gemini API, enforcing JSON output that adheres to the provided Pydantic schema.
    """
    def _do_request(api_key: str):
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=schema,
                temperature=0.2,
            ),
        )
        return response.text
        
    return key_manager.execute_with_failover_sync(_do_request)

async def generate_json_response_async(prompt: str, schema: type) -> str:
    """
    Asynchronous version of generate_json_response.
    """
    async def _do_request_async(api_key: str):
        client = genai.Client(api_key=api_key)
        response = await client.aio.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=schema,
                temperature=0.2,
            ),
        )
        return response.text
        
    return await key_manager.execute_with_failover_async(_do_request_async)
