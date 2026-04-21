import asyncio
from src.agents.master_agent import MasterAgent
from src.agents.discovery_agent import DiscoveryAgent
from src.agents.profile_agent import ProfileAgent
from src.agents.email_agent import EmailAgent

class Orchestrator:
    """
    Manages the overall workflow, communicating with Streamlit to update progress.
    """
    def __init__(self, callback=None):
        self.callback = callback
        self.master = MasterAgent()
        self.discovery = DiscoveryAgent()
        self.profile = ProfileAgent()
        self.email = EmailAgent()

    def update_progress(self, message: str, progress: float = None):
        """
        Sends updates back to the UI (if callback is provided).
        """
        if self.callback:
            self.callback(message, progress)
        else:
            print(message)

    async def run(self, query: str) -> tuple[str, list[dict]]:
        """
        Executes the entire multi-agent lead generation pipeline.
        Returns the generated markdown report and the raw list of leads.
        """
        self.update_progress("Master Agent: Analyzing query and creating plan...", 0.1)
        plan = await self.master.create_plan(query)

        search_queries = plan.get("search_queries", [query])
        # Limit to top 3 queries to keep it fast
        search_queries = search_queries[:3]

        self.update_progress(f"Discovery Agent: Searching for targets using {len(search_queries)} queries...", 0.3)
        leads = await self.discovery.discover_leads(search_queries, max_leads_per_query=3)

        if not leads:
            self.update_progress("No leads discovered.", 1.0)
            return "No leads found for this query.", []

        self.update_progress(f"Profile Agent: Profiling {len(leads)} discovered leads...", 0.5)

        # Profile concurrently
        profile_tasks = [self.profile.build_profile(lead) for lead in leads]
        profiled_leads = await asyncio.gather(*profile_tasks)

        self.update_progress("Email Agent: Hunting for personal emails...", 0.7)

        # Email hunt concurrently
        email_tasks = [self.email.find_email(lead) for lead in profiled_leads]
        final_leads = await asyncio.gather(*email_tasks)

        # Filter leads to only those where we actually found some useful info
        # Ideal: Must have an email. If no email, at least must have website or socials.
        filtered_leads = []
        for lead in final_leads:
            if lead.get("email") or lead.get("website") or lead.get("social_links"):
                filtered_leads.append(lead)

        if not filtered_leads:
             self.update_progress("Could not verify any contact information for the discovered leads.", 1.0)
             return "No valid contact info found.", []

        self.update_progress("Master Agent: Compiling final Markdown report...", 0.9)
        report = await self.master.compile_report(filtered_leads, query)

        self.update_progress("Done!", 1.0)
        return report, filtered_leads
