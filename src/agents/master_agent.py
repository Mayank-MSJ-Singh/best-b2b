import asyncio
import json
from src.tools.llm import generate_completion

class MasterAgent:
    """
    The Master Agent is responsible for analyzing the initial query and planning.
    It takes the final output from sub-agents and constructs a comprehensive Markdown report.
    """

    def __init__(self, model="gpt-5.4"):
        self.model = model

    async def create_plan(self, query: str) -> dict:
        """
        Creates a JSON plan for the sub-agents.
        """
        prompt = f"""
        You are the Master Agent for an automated lead generation and deep research system.
        The user wants to find leads (including name, info, website, socials, and email) based on the following query:
        "{query}"

        Analyze the request and provide a search strategy.
        Return ONLY valid JSON with no markdown formatting. The JSON should have this structure:
        {{
            "search_queries": ["list", "of", "3-5", "duckduckgo", "queries", "to", "find", "these", "specific", "people"],
            "target_persona": "Description of the ideal person we are looking for",
            "required_info": ["Name", "Website", "Socials", "Email"]
        }}
        """

        system_prompt = "You are a master planner and expert in OSINT and lead generation. You output pure JSON."

        response = await generate_completion(prompt, model=self.model, system_prompt=system_prompt)

        try:
            # Strip potential markdown formatting if model didn't listen
            response = response.replace('```json', '').replace('```', '').strip()
            return json.loads(response)
        except json.JSONDecodeError:
            print(f"Failed to parse JSON from Master Agent: {response}")
            # Fallback plan
            return {
                "search_queries": [query, f"top {query}", f"{query} contact"],
                "target_persona": query,
                "required_info": ["Name", "Website", "Socials", "Email"]
            }

    async def compile_report(self, leads: list[dict], query: str) -> str:
        """
        Takes the final verified leads and formats them into a beautiful Markdown file.
        """
        leads_json = json.dumps(leads, indent=2)

        prompt = f"""
        You are the Master Agent. You have collected data on leads for the query: "{query}".
        Here is the raw JSON data containing the best leads found:

        {leads_json}

        Create a highly detailed, extremely professional Markdown report.
        For each lead, include:
        - **Name / Business Name**
        - **Summary/Info**: A brief description of who they are or what they do.
        - **Website**: Their website URL (if found).
        - **Socials**: Links to LinkedIn, Instagram, Reddit, etc. (if found).
        - **Email**: Their verified personal email address.
        - **Sources**: Links to where we found info about them.

        Add an introduction and a conclusion. Make the Markdown beautiful and easy to read.
        """

        system_prompt = "You are an expert report writer and Markdown formatting wizard."

        return await generate_completion(prompt, model=self.model, system_prompt=system_prompt)
