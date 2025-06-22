# Scientific Article Search Engine - User Guide

Welcome to the Scientific Article Search Engine! This guide will help you understand and use the application effectively.

## 1. What is this Application?

This search engine is designed to help you find scientific articles using keyword and semantic search. It leverages the Semantic Scholar API to access a vast database of academic papers. Additionally, it offers AI-powered summarization of article abstracts and a feature to find related articles.

**Key Features:**
*   **Semantic Search:** Goes beyond keywords to understand the meaning of your query and find more relevant articles.
*   **Article Details:** View title, authors, publication year, venue, citation counts, and full abstracts.
*   **Direct Links:** Access the full article on Semantic Scholar or the publisher's website.
*   **AI Summaries:** Get concise AI-generated summaries of article abstracts to quickly grasp the main points.
*   **Related Articles:** Discover other papers related to an article you find interesting.

## 2. How to Use the Search Engine

The application is designed to be intuitive. Here’s how to use it:

### Accessing the Application
*   **Deployed Version:** If a deployed version is available (e.g., via Streamlit Community Cloud or Hugging Face Spaces), navigate to the provided URL in your web browser.
*   **Running Locally (from source code):**
    1.  Ensure you have Python (preferably version 3.12) and `pip` installed.
    2.  Clone the project repository from GitHub.
    3.  Navigate to the `scientific_search_engine` directory in your terminal.
    4.  It's recommended to create a virtual environment:
        ```bash
        python -m venv venv
        source venv/bin/activate  # On Windows: venv\Scripts\activate
        ```
    5.  Install the required dependencies:
        ```bash
        pip install -r requirements.txt
        ```
    6.  Run the Streamlit application:
        ```bash
        streamlit run streamlit_app.py
        ```
    7.  Your browser should automatically open to the application.

### Searching for Articles
1.  **Enter Your Query:** In the main search box, type your search terms. Be as specific as you like. For example:
    *   `dark matter detection methods`
    *   `CRISPR applications in genetic diseases`
    *   `philosophy of artificial intelligence`
2.  **Click "Search Articles":** Press the search button to initiate the search. Please be patient, as it might take a moment to fetch and process results, especially if semantic re-ranking is intensive.

### Understanding Search Results
Each search result will typically display:
*   **Title:** The title of the article.
*   **Authors:** The authors of the paper.
*   **Metadata:** Year of publication, venue (e.g., journal or conference), and citation count.
*   **Semantic Score:** A score indicating how semantically similar the article is to your query (higher is generally more relevant).
*   **Link:** A "[Read Full Article]" link to the article's page on Semantic Scholar or the publisher's site.
*   **Abstract:** Click on "View Abstract" to expand and read the full abstract.

### Using AI Features
For each article, you'll see buttons for additional actions:

*   **"Show Summary":**
    *   Click this button to generate a concise summary of the article's abstract using an AI model.
    *   This can help you quickly understand the paper's essence.
    *   A "Hide Summary" button will appear to collapse it.
    *   *Note: Summarization is only available if the article has an abstract.*

*   **"Find Related":**
    *   Click this button to fetch a list of articles that are related to the current one, based on Semantic Scholar's recommendations.
    *   This is useful for further exploration of a topic.
    *   Results will show titles and links. Click "Hide Related" to collapse this section.
    *   *Note: This feature requires the article to have a valid Paper ID. Sometimes, no related articles might be found by the API.*

## 3. Tips for Effective Searching
*   **Be Specific:** The more specific your query, the more targeted your results will be.
*   **Use Multiple Keywords:** Combine keywords to narrow down your search.
*   **Explore:** Use the "Find Related" feature to branch out from interesting papers.
*   **Check Abstracts and Summaries:** Use these to quickly assess if an article is relevant before clicking through to the full text.

## 4. Troubleshooting and Notes
*   **No Results Found:**
    *   Try rephrasing your query or using different keywords.
    *   The topic might be too niche, or the API might not have indexed papers matching your exact terms.
*   **Slow Loading:**
    *   Fetching and processing articles, especially with semantic search and AI summarization, can take time.
    *   The Semantic Scholar API has rate limits for anonymous users. If many users are accessing a deployed app, or if you search very frequently, you might experience slowdowns or temporary errors (like a 429 error). Usually, waiting a bit and trying again helps.
*   **Summaries or Related Articles Not Appearing:**
    *   Summaries require an abstract to be present for the article.
    *   Related articles depend on the Semantic Scholar API having recommendations for that specific paper. Not all papers will have them.
*   **Model Loading Messages:** When the app first starts (or if resources are reset on a deployed platform), you might see messages like "Initializing Search Client..." or "Initializing Summarizer...". This is normal as the AI models are being loaded into memory.

We hope this search engine helps you in your quest for scientific knowledge!
