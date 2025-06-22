import streamlit as st
from app.search_client import SearchClient
from app.ai_features import Summarizer
import time

# Initialize clients (cached for performance across Streamlit reruns)
# Caching helps avoid reloading models or re-establishing connections on every interaction.
@st.cache_resource
def get_search_client():
    st.write("Initializing Search Client...") # Log message
    client = SearchClient()
    if not client.model: # Check if sentence transformer model loaded
        st.error("Semantic Search model (SentenceTransformer) failed to load. Semantic search quality may be affected or unavailable.")
    return client

@st.cache_resource
def get_summarizer():
    st.write("Initializing Summarizer...") # Log message
    summarizer = Summarizer()
    if not summarizer.summarization_pipeline: # Check if summarization model loaded
        st.error("Summarization model failed to load. Summaries will not be available.")
    return summarizer

# --- Main App UI ---
st.set_page_config(page_title="Scientific Article Search Engine", layout="wide")
st.title("🔬 Scientific Article Search Engine")

# Initialize once
search_client = get_search_client()
summarizer = get_summarizer()

# --- Search Input ---
query = st.text_input("Enter your search query:", placeholder="e.g., quantum computing advancements")

if 'search_results' not in st.session_state:
    st.session_state.search_results = []
if 'related_articles_cache' not in st.session_state:
    st.session_state.related_articles_cache = {} # Cache for related articles: {paper_id: [articles]}
if 'summaries_cache' not in st.session_state:
    st.session_state.summaries_cache = {} # Cache for summaries: {paper_id: "summary"}


if st.button("Search Articles", type="primary"):
    if query:
        st.session_state.search_results = [] # Clear previous results
        st.session_state.related_articles_cache = {} # Clear related articles cache
        st.session_state.summaries_cache = {} # Clear summaries cache

        with st.spinner(f"Searching for '{query}'... This may take a moment."):
            # Using a moderate semantic_rerank_limit for UI responsiveness
            # Ensure 'abstract' and 'paperId' are fetched for summarizer and related articles
            results = search_client.search_articles(
                query,
                fields="title,authors,year,abstract,url,paperId,venue,citationCount",
                limit=10,
                semantic_rerank_limit=20 # Fetch more for better semantic ranking, then show top 10
            )
            if results:
                st.session_state.search_results = results
                st.success(f"Found {len(results)} articles.")
            else:
                st.warning("No articles found for your query, or an API error occurred.")
    else:
        st.warning("Please enter a search query.")

# --- Display Search Results ---
if st.session_state.search_results:
    st.markdown("---")
    st.subheader("Search Results:")

    for i, article in enumerate(st.session_state.search_results):
        col1, col2 = st.columns([0.8, 0.2]) # Proportions for article info and actions

        with col1:
            st.markdown(f"#### {i+1}. {article.get('title', 'No Title')}")

            authors_list = article.get('authors', [])
            if authors_list:
                st.markdown(f"**Authors:** {', '.join([author.get('name', 'N/A') for author in authors_list])}")

            year = article.get('year')
            venue = article.get('venue')
            citations = article.get('citationCount')
            meta_info = []
            if year: meta_info.append(f"**Year:** {year}")
            if venue: meta_info.append(f"**Venue:** {venue}")
            if citations is not None: meta_info.append(f"**Citations:** {citations}")
            if meta_info: st.markdown(" | ".join(meta_info))

            if article.get('url'):
                st.markdown(f"[Read Full Article]({article.get('url')})", unsafe_allow_html=True)

            if article.get('semantic_score'):
                 st.caption(f"Semantic Score: {article.get('semantic_score'):.4f}")

            # Abstract (collapsible)
            abstract = article.get('abstract', 'No abstract available.')
            with st.expander("View Abstract"):
                st.write(abstract)

        with col2: # Action buttons column
            paper_id = article.get('paperId')
            if not paper_id: # Generate a fallback key if paperId is missing (e.g. for caching)
                paper_id = f"no_id_{i}"

            # Summarization Button
            if abstract and abstract != 'No abstract available.' and summarizer.summarization_pipeline:
                summary_key = f"summary_{paper_id}"
                if summary_key not in st.session_state.summaries_cache:
                    if st.button("Show Summary", key=f"summarize_btn_{paper_id}_{i}", help="Generate AI Summary"):
                        with st.spinner("Generating summary..."):
                            summary_text = summarizer.summarize_text(abstract, max_length=100, min_length=30)
                            st.session_state.summaries_cache[summary_key] = summary_text
                            st.rerun() # Rerun to display the summary

                if summary_key in st.session_state.summaries_cache:
                    st.success("Summary:")
                    st.write(st.session_state.summaries_cache[summary_key])
                    if st.button("Hide Summary", key=f"hide_summary_btn_{paper_id}_{i}"):
                        del st.session_state.summaries_cache[summary_key]
                        st.rerun()

            # Related Articles Button
            if article.get('paperId'): # Only show if paperId is available
                related_key = f"related_{article.get('paperId')}"
                if related_key not in st.session_state.related_articles_cache:
                    if st.button("Find Related", key=f"related_btn_{article.get('paperId')}_{i}", help="Find Related Articles"):
                        with st.spinner("Fetching related articles..."):
                            time.sleep(0.5) # Small delay before API call
                            related_results = search_client.get_related_articles(article.get('paperId'), limit=3)
                            st.session_state.related_articles_cache[related_key] = related_results if related_results else "Not found"
                            st.rerun()

        # Display Related Articles (if fetched and button was in col2)
        if article.get('paperId'):
            related_key = f"related_{article.get('paperId')}"
            if related_key in st.session_state.related_articles_cache:
                related_data = st.session_state.related_articles_cache[related_key]
                if related_data == "Not found":
                    st.info(f"No related articles found for '{article.get('title', 'this article')}'.")
                elif related_data: # Check if list is not empty
                    st.markdown("---")
                    st.markdown(f"##### Related to: *{article.get('title', 'this article')}*")
                    for rel_idx, rel_article in enumerate(related_data):
                        st.markdown(f"- **{rel_article.get('title', 'No Title')}** ({rel_article.get('year', 'N/Y')})")
                        if rel_article.get('url'):
                            st.markdown(f"  [Link]({rel_article.get('url')})", unsafe_allow_html=True)
                    # Add a button to hide/clear related articles for this item
                    if st.button("Hide Related", key=f"hide_related_btn_{article.get('paperId')}_{i}"):
                        del st.session_state.related_articles_cache[related_key]
                        st.rerun()
        st.markdown("---") # Separator for each article

# Footer or additional info
st.sidebar.header("About")
st.sidebar.info(
    "This search engine uses the Semantic Scholar API to find scientific articles. "
    "It employs semantic search for relevance and can generate AI-powered summaries."
)
st.sidebar.markdown("---")
st.sidebar.header("Tips for Searching")
st.sidebar.markdown("- Use specific keywords for better results.")
st.sidebar.markdown("- Explore 'Related Articles' to discover more.")
st.sidebar.markdown("- AI Summaries provide a quick overview of abstracts.")

# How to run:
# Ensure you are in the `scientific_search_engine` directory.
# Then run: streamlit run streamlit_app.py
# (The `app` directory containing `search_client.py` and `ai_features.py` should be in the same parent directory or accessible via PYTHONPATH)
# For this structure, if `scientific_search_engine` is the root, and `streamlit_app.py` is inside it,
# and `app` is also inside it, imports like `from app.search_client import SearchClient` should work.
# If `streamlit_app.py` is at the same level as the `scientific_search_engine` directory,
# you might need to adjust imports or PYTHONPATH.
# Assuming `scientific_search_engine` is the root and `streamlit_app.py` is inside it.
# And `app` is a subdirectory of `scientific_search_engine`.
# Correct structure for imports:
# scientific_search_engine/
# |-- streamlit_app.py
# |-- app/
# |   |-- __init__.py (can be empty)
# |   |-- search_client.py
# |   |-- ai_features.py
# |-- data/
# |-- tests/

# To ensure modules are found, create an empty `__init__.py` in the `app` directory.
# Then, from the `scientific_search_engine` directory, run `streamlit run streamlit_app.py`.
# If `streamlit_app.py` is in the root, and `app` is a subdir, then it's fine.
# The current structure is `scientific_search_engine/streamlit_app.py`
# and `scientific_search_engine/app/...`. This should work.
# I will add the __init__.py file.
