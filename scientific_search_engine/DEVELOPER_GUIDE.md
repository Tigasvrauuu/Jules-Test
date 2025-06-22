# Scientific Article Search Engine - Developer Guide

This guide provides information for developers looking to understand, maintain, or contribute to the Scientific Article Search Engine project.

## 1. Project Overview

The application is a Streamlit-based web interface that allows users to search for scientific articles. It uses the Semantic Scholar API for fetching article data and employs sentence transformers for semantic search capabilities and Hugging Face Transformers for AI-powered abstract summarization.

**Core Technologies:**
*   **Python 3.12**
*   **Streamlit:** For the web user interface.
*   **Semantic Scholar API:** As the data source for scientific articles.
*   **sentence-transformers:** For generating embeddings for semantic search and re-ranking.
    *   Model used: `all-MiniLM-L6-v2`
*   **transformers (Hugging Face):** For AI-powered summarization.
    *   Model used: `sshleifer/distilbart-cnn-6-6`
*   **pytest:** For unit testing.

## 2. Project Structure

The project is organized as follows:

```
scientific_search_engine/
├── app/                     # Core backend logic
│   ├── __init__.py          # Makes 'app' a Python package
│   ├── search_client.py     # Handles API interaction with Semantic Scholar and semantic search logic
│   └── ai_features.py       # Contains AI model integrations (e.g., Summarizer)
├── data/                    # (Currently unused, could be for caching, datasets, etc.)
├── tests/                   # Unit tests
│   ├── __init__.py          # Makes 'tests' a Python package
│   ├── test_search_client.py
│   └── test_ai_features.py
├── streamlit_app.py         # Main Streamlit application script (UI)
├── requirements.txt         # Python dependencies
├── USER_GUIDE.md            # Guide for end-users
├── DEVELOPER_GUIDE.md       # This file
└── deployment_instructions.md # Instructions for deploying the application
```

## 3. Key Components

### `app/search_client.py`
*   **`SearchClient` Class:**
    *   Initializes the `SentenceTransformer` model for embeddings.
    *   `_keyword_search()`: Performs a basic keyword search against the Semantic Scholar `/paper/search` endpoint.
    *   `search_articles()`:
        1.  Fetches an initial set of candidates via `_keyword_search`.
        2.  Generates embeddings for the query and article texts (title + abstract).
        3.  Uses `util.cos_sim` from `sentence-transformers` to calculate cosine similarity.
        4.  Re-ranks articles based on semantic scores.
        5.  Includes a fallback to keyword search if the embedding model fails to load.
    *   `get_related_articles()`: Fetches recommended papers using the Semantic Scholar `/paper/{paper_id}/recommendations` endpoint.

### `app/ai_features.py`
*   **`Summarizer` Class:**
    *   Initializes a Hugging Face `pipeline` for summarization with the `sshleifer/distilbart-cnn-6-6` model.
    *   `summarize_text()`: Takes text (e.g., an abstract) and returns a generated summary. Handles empty or very short input.

### `streamlit_app.py`
*   The main entry point for the user interface.
*   Uses Streamlit widgets (`st.text_input`, `st.button`, `st.expander`, etc.) to create the UI.
*   Instantiates `SearchClient` and `Summarizer` (using `@st.cache_resource` to avoid reloading models on every interaction).
*   Manages application state (search results, cached summaries, related articles) using `st.session_state`.
*   Calls methods from `SearchClient` and `Summarizer` to perform actions based on user input.
*   Displays results, summaries, and related articles.

## 4. Setting Up the Development Environment

1.  **Clone the Repository:**
    ```bash
    # git clone <repository_url>
    cd scientific_search_engine
    ```
2.  **Python Version:** Ensure you have Python 3.12.x installed. You can use a version manager like `pyenv`.
3.  **Create a Virtual Environment:** (Recommended)
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```
4.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
    This will install all necessary packages, including `pytest` for testing. The `torch` version specified is CPU-only. If you have a compatible GPU and want to use it, you might need to adjust the `torch` installation line in `requirements.txt`.

## 5. Running the Application Locally

Once the environment is set up:
```bash
streamlit run streamlit_app.py
```
This will start the Streamlit development server, and the application should open in your web browser.

## 6. Running Tests

Unit tests are written using `pytest`.
1.  Ensure all development dependencies (including `pytest` and `pytest-mock`) are installed from `requirements.txt`.
2.  From the root `scientific_search_engine` directory, run:
    ```bash
    pytest
    ```
    This will discover and run all tests in the `tests/` directory.

## 7. API Usage and Rate Limiting

*   The application uses the public Semantic Scholar API.
*   This API has rate limits for anonymous users (typically around 100 requests per 5 minutes, but this can vary).
*   The `search_client.py` includes small `time.sleep(1)` calls before certain API requests as a basic mitigation, but this is not a robust solution for high-volume use.
*   If developing features that make many API calls, or for a production deployment, consider:
    *   Requesting an API key from Semantic Scholar for higher rate limits.
    *   Implementing more sophisticated rate limit handling (e.g., exponential backoff, checking `Retry-After` headers if provided by the API).

## 8. Potential Future Enhancements

*   **API Key Integration:** Allow users or deployments to provide a Semantic Scholar API key.
*   **Advanced Error Handling:** More robust error handling for API issues, model loading failures, etc.
*   **UI/UX Improvements:**
    *   Pagination for search results.
    *   More sophisticated loading indicators.
    *   Custom styling.
    *   User accounts and search history (would significantly increase complexity).
*   **Additional AI Features:**
    *   **Query Expansion:** Suggest related search terms.
    *   **Question Answering:** Allow users to ask questions about article content.
    *   **Knowledge Graph Integration:** Link entities across papers.
*   **Caching Strategies:** More advanced caching for API responses or embeddings if performance becomes an issue (e.g., using a disk cache or a simple database).
*   **Alternative Models:** Experiment with different embedding or summarization models for performance/accuracy trade-offs.
*   **Containerization:** Package the application with Docker for more consistent deployment across different environments.

## 9. Deployment

Refer to `deployment_instructions.md` for detailed steps on deploying the application to platforms like Streamlit Community Cloud or Hugging Face Spaces.

---

This guide should provide a good starting point for developers. Happy coding!
