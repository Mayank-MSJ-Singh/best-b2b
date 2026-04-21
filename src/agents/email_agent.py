import json
import asyncio
from src.tools.llm import generate_completion
from src.tools.search import search_duckduckgo
from src.tools.email_filter import get_best_personal_emails
from src.tools.scraper import fetch_page_content

class EmailAgent:
    """
    Dedicated agent to find and filter personal emails.
    It takes the enriched profile, looks at the extracted context, and if no email is found,
    it runs a dedicated search. Finally, it uses the strict filter to select the best email.
    """
    def __init__(self, model="gpt-5.4-mini"):
        self.model = model

    async def find_email(self, lead: dict) -> dict:
        name = lead.get("name", "")
        context_text = lead.get("raw_contact_context", "")
        website = lead.get("website", "")

        emails_found = []

        # Step 1: Look in the already scraped context
        if context_text:
            emails_found.extend(get_best_personal_emails(context_text))

        # Step 2: If no good email found, do a targeted search
        if not emails_found:
            query = f'"{name}" email OR contact'
            if website:
                query += f' site:{website.replace("https://", "").replace("http://", "").split("/")[0]}'

            search_results = await search_duckduckgo(query, max_results=3)
            search_text = " ".join([res.get("snippet", "") for res in search_results])

            emails_found.extend(get_best_personal_emails(search_text))

        # Step 3: If still no email, scrape the website's contact page (heuristic)
        if not emails_found and website:
            # Try to guess contact page
            contact_url = website.rstrip('/') + '/contact'
            content = await fetch_page_content(contact_url)
            if content:
                 emails_found.extend(get_best_personal_emails(content))

        # Step 4: Use LLM to pick the absolute best personal email if multiple exist
        best_email = None
        emails_found = list(set(emails_found)) # unique

        if len(emails_found) == 1:
            best_email = emails_found[0]
        elif len(emails_found) > 1:
            prompt = f"""
            Target Entity: {name}
            Found Emails: {json.dumps(emails_found)}

            Select the single best PERSONAL email for this entity.
            Do not select role-based emails (info@, sales@, etc.) unless absolutely nothing else exists.
            If none are good, return "null".
            Return ONLY the email string as plain text. No quotes, no markdown.
            """
            response = await generate_completion(
                prompt,
                model=self.model,
                system_prompt="You return only a single email address string or the word null."
            )
            response = response.strip()
            if response.lower() != "null" and "@" in response:
                best_email = response

        lead["email"] = best_email

        # Clean up intermediate data
        if "raw_contact_context" in lead:
            del lead["raw_contact_context"]

        return lead
