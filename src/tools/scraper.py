import aiohttp
from bs4 import BeautifulSoup
import asyncio

async def fetch_page_content(url: str, timeout: int = 10) -> str:
    """
    Fetches the content of a webpage and extracts visible text.
    """
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=timeout) as response:
                if response.status == 200:
                    html = await response.text()
                    soup = BeautifulSoup(html, "html.parser")

                    # Remove script and style elements
                    for script in soup(["script", "style"]):
                        script.extract()

                    text = soup.get_text(separator=' ', strip=True)
                    # Limit to the first 5000 characters to prevent massive payloads
                    return text[:5000]
                else:
                    return ""
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return ""
