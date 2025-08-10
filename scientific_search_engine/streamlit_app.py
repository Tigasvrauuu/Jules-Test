import streamlit as st
from app.search_client import SearchClient
from app.ai_client import AIClient

# --- Client Initialization ---
@st.cache_resource
def get_search_client():
    """Initializes the SearchClient, cached for performance."""
    return SearchClient()

@st.cache_resource
def get_ai_client():
    """Initializes the AIClient, cached for performance."""
    return AIClient()

# --- Main App UI ---
st.set_page_config(page_title="AI-Powered Web Search", layout="wide")
st.title("🚀 AI-Powered Web Search")
st.caption("Your smart gateway to the web.")

# Initialize clients
search_client = get_search_client()
ai_client = get_ai_client()

# --- Search Input ---
query = st.text_input(
    "Enter your search query:",
    placeholder="e.g., C.S. Lewis books PDF"
)

# Initialize session state variables
if 'search_results' not in st.session_state:
    st.session_state.search_results = []
if 'ai_overview' not in st.session_state:
    st.session_state.ai_overview = None

if st.button("Search", type="primary"):
    if query:
        # Clear previous results
        st.session_state.search_results = []
        st.session_state.ai_overview = None

        with st.spinner(f"Searching for '{query}'..."):
            # Fetch search results
            results = search_client.search(query, limit=20)
            if results:
                st.session_state.search_results = results
                st.success(f"Found {len(results)} results.")

                # Fetch AI overview
                with st.spinner("🤖 Generating AI Overview..."):
                    overview = ai_client.get_ai_overview(query)
                    st.session_state.ai_overview = overview
            else:
                st.warning("No results found for your query.")
    else:
        st.warning("Please enter a search query.")

# --- Display AI Overview ---
if st.session_state.ai_overview:
    st.markdown("---")
    st.subheader("🤖 AI Overview")
    st.markdown(st.session_state.ai_overview)

# --- Display Search Results ---
if st.session_state.search_results:
    st.markdown("---")
    st.subheader("Web Results")

    for i, result in enumerate(st.session_state.search_results):
        st.markdown(f"#### {i+1}. {result.get('title', 'No Title')}")
        st.markdown(f"[{result.get('url')}]({result.get('url')})")
        st.caption(result.get('snippet', 'No snippet available.'))
        st.markdown("---") # Separator for each result

# --- Sidebar ---
st.sidebar.header("About")
st.sidebar.info(
    "This search engine uses the Brave API to provide web search results "
    "and generate AI-powered overviews for your queries. It also has "
    "special support for finding file types."
)
st.sidebar.header("How to Use")
st.sidebar.markdown("- **General Search:** Enter any query to search the web.")
st.sidebar.markdown(
    "- **File Type Search:** Add a file type like `pdf` or `epub` to your query "
    "to prioritize links to those files (e.g., `annual report 2023 pdf`)."
)
