import json
import asyncio
from src.tools.llm import generate_completion
from src.tools.search import search_duckduckgo
from src.tools.scraper import fetch_page_content

class ProfileAgent:
    """
    The Profile Agent takes a discovered person/business and searches deeply for their online presence
    (Website, LinkedIn, Instagram, Reddit, etc.) and scrapes content to find contextual data.
    """
    def __init__(self, model="gpt-5.4-mini"):
        self.model = model

    async def build_profile(self, lead: dict) -> dict:
        """
        Takes a basic lead dict {"name": ..., "source_url": ..., "brief_info": ...}
        and enriches it with more URLs and scraped text context.
        """
        name = lead.get("name", "")
        if not name:
            return lead

        # Search for social profiles and website
        search_query = f"{name} official website OR LinkedIn OR Instagram"
        search_results = await search_duckduckgo(search_query, max_results=5)

        urls_to_scrape = [lead.get("source_url")]
        for res in search_results:
            link = res.get("link")
            if link and link not in urls_to_scrape:
                urls_to_scrape.append(link)

        # Scrape top 3 URLs to gather context
        urls_to_scrape = [u for u in urls_to_scrape if u][:3]
        scrape_tasks = [fetch_page_content(url) for url in urls_to_scrape]
        scraped_contents = await asyncio.gather(*scrape_tasks)

        # Combine scraped content for the LLM to analyze
        combined_context = ""
        for i, content in enumerate(scraped_contents):
            url = urls_to_scrape[i]
            if content:
                combined_context += f"--- Content from {url} ---\n{content[:1500]}\n\n"

        # Ask LLM to extract structured profile
        prompt = f"""
        You are an expert OSINT profiler.
        Target Entity: {name}
        Initial Info: {lead.get('brief_info', '')}

        Here is text scraped from various pages related to them:
        {combined_context}

        Extract a structured profile.
        Return ONLY valid JSON. Format:
        {{
            "website": "URL or null",
            "social_links": ["list of URLs to socials like LinkedIn, Insta"],
            "description": "Comprehensive description of who they are",
            "context_text_for_email_search": "Extract any raw text that looks like it might contain contact info, email addresses, or patterns. Include raw emails if you see them."
        }}
        """

        response = await generate_completion(
            prompt,
            model=self.model,
            system_prompt="You are an expert data extractor. Output pure JSON."
        )

        try:
            response = response.replace('```json', '').replace('```', '').strip()
            profile_data = json.loads(response)

            # Merge
            lead["website"] = profile_data.get("website")
            lead["social_links"] = profile_data.get("social_links", [])
            lead["description"] = profile_data.get("description", lead.get("brief_info"))
            lead["raw_contact_context"] = profile_data.get("context_text_for_email_search", "")

        except Exception as e:
            print(f"Profile Agent failed to parse JSON for {name}: {e}")
            lead["website"] = None
            lead["social_links"] = []
            lead["description"] = lead.get("brief_info")
            lead["raw_contact_context"] = combined_context[:2000] # Fallback to raw text

        return lead
