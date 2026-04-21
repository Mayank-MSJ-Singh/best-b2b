import os
from openai import AsyncOpenAI

def get_llm_client() -> AsyncOpenAI:
    # Ensure OPENAI_API_KEY is available in the environment
    api_key = os.environ.get("OPENAI_API_KEY", "")
    return AsyncOpenAI(api_key=api_key)

async def generate_completion(
    prompt: str,
    model: str = "gpt-5.4-mini",
    system_prompt: str = "You are a helpful AI agent."
) -> str:
    """
    Generate a response from the OpenAI API asynchronously.
    """
    client = get_llm_client()
    try:
        response = await client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"Error calling OpenAI API ({model}): {e}")
        return ""
