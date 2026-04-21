import asyncio
from src.agents.master_agent import MasterAgent
from src.agents.discovery_agent import DiscoveryAgent
from src.agents.profile_agent import ProfileAgent
from src.agents.email_agent import EmailAgent

async def test():
    print("Testing Master Agent plan...")
    master = MasterAgent()
    plan = await master.create_plan("real estate agents in Austin")
    print(plan)

    if plan:
        print("\nTesting Discovery Agent...")
        discovery = DiscoveryAgent()
        leads = await discovery.discover_leads(plan["search_queries"][:1], max_leads_per_query=1)
        print(leads)

        if leads:
            print("\nTesting Profile Agent...")
            profile = ProfileAgent()
            enriched_lead = await profile.build_profile(leads[0])
            print(enriched_lead)

            print("\nTesting Email Agent...")
            email_agent = EmailAgent()
            final_lead = await email_agent.find_email(enriched_lead)
            print(final_lead)

if __name__ == "__main__":
    asyncio.run(test())
