import json
from src.tools.llm import generate_completion
from src.tools.search import search_duckduckgo
from src.tools.scraper import fetch_page_content
import asyncio

class DiscoveryAgent:
    """
    The Discovery Agent takes broad search queries, searches the web, and identifies specific people/businesses.
    """
    def __init__(self, model="gpt-5.4-mini"):
        self.model = model

    async def discover_leads(self, search_queries: list[str], max_leads_per_query: int = 2) -> list[dict]:
        """
        Runs search queries and parses results to find potential entities (people/businesses).
        """
        all_leads = []

        # We can run searches concurrently
        search_tasks = [search_duckduckgo(query, max_results=5) for query in search_queries]
        search_results_list = await asyncio.gather(*search_tasks)

        for i, results in enumerate(search_results_list):
            query = search_queries[i]

            # Use LLM to extract entities from search results
            prompt = f"""
            I ran a web search for: "{query}"
            Here are the top results:
            {json.dumps(results, indent=2)}

            Identify up to {max_leads_per_query} distinct target people or businesses mentioned in these results that match the intent of the query.
            Return ONLY a JSON list of objects. No markdown, no explanation.
            Format:
            [
                {{
                    "name": "Person or Business Name",
                    "source_url": "URL where they were found",
                    "brief_info": "1 sentence about them"
                }}
            ]
            If none found, return [].
            """

            response = await generate_completion(
                prompt,
                model=self.model,
                system_prompt="You are an expert data extractor. You output pure JSON arrays."
            )

            try:
                response = response.replace('```json', '').replace('```', '').strip()
                extracted_leads = json.loads(response)
                if isinstance(extracted_leads, list):
                    all_leads.extend(extracted_leads)
            except Exception as e:
                print(f"Discovery Agent failed to parse JSON for query '{query}': {e}")

        # Deduplicate by name
        unique_leads = {}
        for lead in all_leads:
            name = lead.get('name', '').strip()
            if name and name not in unique_leads:
                unique_leads[name] = lead

        return list(unique_leads.values())
