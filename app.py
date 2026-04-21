import streamlit as st
import asyncio
import nest_asyncio
import os

# Allow asyncio to run in Streamlit
nest_asyncio.apply()

from src.core.orchestrator import Orchestrator

st.set_page_config(page_title="Multi-Agent Lead Generator", layout="wide")

st.title("🕵️ Multi-Agent Deep Lead Generator")
st.markdown("""
This system uses a team of AI agents to find highly specific people or businesses,
scans their online presence, and finds their **verified personal emails**.
""")

# API Key input in sidebar
with st.sidebar:
    st.header("Configuration")
    api_key = st.text_input("OpenAI API Key", type="password")
    st.markdown("[Get an API key here](https://platform.openai.com/account/api-keys)")
    st.markdown("---")
    st.markdown("**Agents working for you:**")
    st.markdown("- 🧠 **Master Agent**: Plans & compiles report (`gpt-5.4`)")
    st.markdown("- 🔍 **Discovery Agent**: Finds entities (`gpt-5.4-mini`)")
    st.markdown("- 📝 **Profile Agent**: Scrapes & enriches data (`gpt-5.4-mini`)")
    st.markdown("- 📧 **Email Agent**: Filters and verifies emails (`gpt-5.4-mini`)")

query = st.text_input("Enter your target niche & location", placeholder="e.g. Top real estate agents in Miami")

if st.button("Start Deep Research"):
    if not api_key:
        st.error("Please enter your OpenAI API key in the sidebar to continue.")
    elif not query:
        st.warning("Please enter a query.")
    else:
        # Set the environment variable for the run
        os.environ["OPENAI_API_KEY"] = api_key

        progress_bar = st.progress(0)
        status_text = st.empty()

        def update_ui(message: str, progress: float = None):
            status_text.text(message)
            if progress is not None:
                progress_bar.progress(progress)

        orchestrator = Orchestrator(callback=update_ui)

        with st.spinner("Agents are working... this may take a few minutes."):
            # Run the async orchestrator
            try:
                loop = asyncio.get_event_loop()
                report, raw_leads = loop.run_until_complete(orchestrator.run(query))

                st.success("Research Complete!")

                st.subheader("Final Report")
                st.markdown(report)

                st.download_button(
                    label="Download Report as Markdown",
                    data=report,
                    file_name=f"leads_report.md",
                    mime="text/markdown"
                )

                with st.expander("View Raw JSON Data"):
                    st.json(raw_leads)

            except Exception as e:
                st.error(f"An error occurred during research: {e}")
