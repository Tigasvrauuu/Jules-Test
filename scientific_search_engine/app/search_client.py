import requests
from sentence_transformers import SentenceTransformer, util
import torch
import time # Import time for adding delays

class SearchClient:
    def __init__(self, api_url="https://api.semanticscholar.org/graph/v1", model_name='all-MiniLM-L6-v2'):
        self.api_url = api_url
        # Load a pre-trained sentence transformer model
        # Using a relatively small model for efficiency. Other models can be used for higher accuracy.
        # List of models: https://www.sbert.net/docs/pretrained_models.html
        try:
            self.model = SentenceTransformer(model_name)
        except Exception as e:
            print(f"Error loading SentenceTransformer model: {e}")
            print("Ensure you have internet connectivity to download the model for the first time.")
            self.model = None

    def search_articles(self, query, fields="title,authors,year,abstract,url,paperId", limit=10, semantic_rerank_limit=50):
        """
        Searches for scientific articles using the Semantic Scholar API (keyword search)
        and then re-ranks them using semantic similarity.

        Args:
            query (str): The search query.
            fields (str, optional): Comma-separated list of fields to retrieve from Semantic Scholar.
                                     Defaults to "title,authors,year,abstract,url,paperId".
                                     'title' and 'abstract' are recommended for semantic search.
            limit (int, optional): Final number of results to return after re-ranking. Defaults to 10.
            semantic_rerank_limit (int, optional): Number of initial results to fetch from keyword
                                                   search for semantic re-ranking. A larger number
                                                   might yield better semantic matches but increases
                                                   processing time. Defaults to 50.

        Returns:
            list: A list of dictionaries, where each dictionary represents an article,
                  sorted by semantic similarity. Returns an empty list if an error occurs.
        """
        if not self.model:
            print("Semantic search model not loaded. Falling back to keyword search.")
            return self._keyword_search(query, fields, limit)

        # Step 1: Fetch a larger pool of candidates using keyword search
        # Ensure 'abstract' and 'title' are fetched for embedding generation
        required_fields_for_semantic = set(fields.split(','))
        required_fields_for_semantic.add('title')
        required_fields_for_semantic.add('abstract')

        # Ensure no duplicate fields if user already included them
        final_fields_for_keyword_search = ",".join(list(required_fields_for_semantic))

        print(f"Fetching {semantic_rerank_limit} candidates for semantic re-ranking...")
        # Add a small delay to be respectful to the API
        time.sleep(1) # Sleep for 1 second before the main candidate fetching call
        candidate_articles = self._keyword_search(query, final_fields_for_keyword_search, semantic_rerank_limit)

        if not candidate_articles:
            print("No initial articles found from keyword search.")
            return []

        print(f"Re-ranking {len(candidate_articles)} candidates using semantic similarity...")

        # Step 2: Prepare texts for embedding
        # We'll use title and abstract (if available) for creating embeddings
        article_texts = []
        valid_articles = []
        for article in candidate_articles:
            title = article.get('title', '')
            abstract = article.get('abstract', '')
            # Concatenate title and abstract for a richer semantic representation
            text_to_embed = title + " " + (abstract if abstract else "")
            if text_to_embed.strip(): # Only consider articles with some text
                article_texts.append(text_to_embed.strip())
                valid_articles.append(article)
            else:
                # If no text, we can't semantically rank it in this way
                print(f"Warning: Article ID {article.get('paperId', 'N/A')} has no title/abstract for embedding.")


        if not valid_articles:
            print("No articles with sufficient text content found for semantic ranking.")
            return []

        # Step 3: Generate embeddings for the query and the article texts
        try:
            query_embedding = self.model.encode(query, convert_to_tensor=True)
            article_embeddings = self.model.encode(article_texts, convert_to_tensor=True, show_progress_bar=True)
        except Exception as e:
            print(f"Error generating embeddings: {e}")
            # Fallback to keyword results if embedding fails
            return candidate_articles[:limit]


        # Step 4: Calculate cosine similarity between the query and each article
        # Cosine similarity is a good measure for semantic similarity with sentence embeddings
        cosine_scores = util.cos_sim(query_embedding, article_embeddings)[0] # We get a 1xN tensor, so take the first row

        # Step 5: Sort articles by similarity score
        # We pair scores with articles, sort, and then extract the articles
        scored_articles = []
        for i, article in enumerate(valid_articles):
            article_with_score = article.copy() # Avoid modifying original dicts if they are reused
            article_with_score['semantic_score'] = cosine_scores[i].item() # Add score to article dict
            scored_articles.append(article_with_score)

        # Sort by score in descending order
        reranked_articles = sorted(scored_articles, key=lambda x: x['semantic_score'], reverse=True)

        print("Semantic re-ranking complete.")
        return reranked_articles[:limit]


    def _keyword_search(self, query, fields, limit):
        """
        Helper method for basic keyword search using Semantic Scholar API.
        """
        search_url = f"{self.api_url}/paper/search"
        params = {
            "query": query,
            "fields": fields,
            "limit": limit
        }
        try:
            response = requests.get(search_url, params=params)
            response.raise_for_status()
            data = response.json()
            results = data.get("data", [])
            if not results and 'papers' in data :
                 results = data.get("papers", [])
            return results
        except requests.exceptions.RequestException as e:
            print(f"Error during API keyword request: {e}")
            return []
        except ValueError as e:
            print(f"Error decoding JSON response from keyword search: {e}")
            return []

    def get_related_articles(self, paper_id, fields="title,authors,year,url,paperId", limit=5):
        """
        Fetches related articles (recommendations) for a given paper_id using the Semantic Scholar API.

        Args:
            paper_id (str): The Semantic Scholar paper ID of the source article.
            fields (str, optional): Comma-separated list of fields to retrieve for related articles.
                                     Defaults to "title,authors,year,url,paperId".
            limit (int, optional): Maximum number of related articles to return. Defaults to 5.

        Returns:
            list: A list of dictionaries, where each dictionary represents a related article.
                  Returns an empty list if an error occurs or no related articles are found.
        """
        if not paper_id:
            print("Error: paper_id is required to get related articles.")
            return []

        recommendations_url = f"{self.api_url}/paper/{paper_id}/recommendations"
        params = {
            "fields": fields,
            "limit": limit  # The API might have its own internal limit for recommendations
        }
        print(f"\nFetching related articles for paper ID: {paper_id}...")
        time.sleep(1) # Respect API rate limits

        try:
            response = requests.get(recommendations_url, params=params)
            response.raise_for_status()
            data = response.json()
            # The recommendations endpoint structures results under "recommendedPapers"
            related_papers = data.get("recommendedPapers", [])

            # The API might return more than requested `limit` if its internal paging differs,
            # so we ensure to cap it here if necessary.
            # However, the `limit` param in S2 API for recommendations might not be strictly enforced
            # or might behave differently than search. For now, we trust it mostly.
            return related_papers[:limit]
        except requests.exceptions.RequestException as e:
            print(f"Error fetching related articles for paper ID {paper_id}: {e}")
            return []
        except ValueError as e:
            print(f"Error decoding JSON for related articles (paper ID {paper_id}): {e}")
            return []


if __name__ == '__main__':
    from ai_features import Summarizer # Import the new Summarizer class

    client = SearchClient()
    summarizer = Summarizer() # Initialize the summarizer

    if not client.model:
        print("SearchClient model loading failure. Semantic search might be impacted.")
        # Allow to continue if summarizer is okay, or exit if core search model fails.
        # For now, we'll let it proceed to see if summarizer works.

    if not summarizer.summarization_pipeline:
        print("Summarizer pipeline loading failure. Summarization will not be available.")
        # Depending on requirements, one might choose to exit here too.

    search_query = "CRISPR gene editing applications in cancer therapy"
    print(f"\n--- Semantic Search for: '{search_query}' ---")

    # Ensure 'abstract' is part of fields for summarization
    articles = client.search_articles(search_query,
                                      fields="title,authors,year,abstract,url,venue,citationCount,paperId",
                                      limit=1,
                                      semantic_rerank_limit=5) # Reduced rerank limit further to avoid rate limits

    if articles:
        top_article = articles[0]
        print(f"\n--- Top Article (Score: {top_article.get('semantic_score', 'N/A'):.4f}) ---")
        print(f"Title: {top_article.get('title')}")
        authors = top_article.get('authors')
        if authors:
            print(f"Authors: {', '.join([author['name'] for author in authors if 'name' in author])}")
        else:
            print("Authors: Not available")
        print(f"Year: {top_article.get('year')}")
        # print(f"Venue: {top_article.get('venue')}")
        # print(f"Citation Count: {top_article.get('citationCount')}")
        print(f"URL: {top_article.get('url')}")
        top_paper_id = top_article.get('paperId')
        print(f"Paper ID: {top_paper_id}")

        article_abstract = top_article.get('abstract')
        if article_abstract and summarizer.summarization_pipeline:
            print(f"\nOriginal Abstract (first 200 chars): {article_abstract[:200]}...")
            summary = summarizer.summarize_text(article_abstract, max_length=80, min_length=25)
            print(f"\nAI Generated Summary:\n{summary}")
        elif not article_abstract:
            print("\nNo abstract available for summarization.")
        else:
            print("\nSummarizer not available, skipping summarization.")

        if top_paper_id:
            related = client.get_related_articles(top_paper_id, limit=2) # Fetch 2 related
            if related:
                print(f"\n--- Found {len(related)} Related Articles for '{top_article.get('title')}' ---")
                for i, rel_article in enumerate(related):
                    print(f"\n--- Related Article {i+1} ---")
                    print(f"Title: {rel_article.get('title')}")
                    # Add more details if needed
            else:
                print(f"No related articles found for paper ID {top_paper_id} or an error occurred.")
        else:
            print("Could not fetch related articles as the top article has no paperId.")
    else:
        print("No articles found from semantic search or an error occurred.")

    # Keep keyword search example if needed for other tests, or comment out
    # print("\n--- Example: Keyword search (using the internal method for comparison or fallback) ---")
    # time.sleep(1)
    # keyword_articles = client._keyword_search(search_query,
    #                                          fields="title,authors,year,url",
    #                                          limit=3)
    # if keyword_articles:
    #     print(f"\nFound {len(keyword_articles)} articles via keyword search:")
    #     for i, article in enumerate(keyword_articles):
    #         print(f"\n--- Keyword Article {i+1} ---")
    #         print(f"Title: {article.get('title')}")
    #         authors = article.get('authors')
    #         if authors:
    #              print(f"Authors: {', '.join([author['name'] for author in authors if 'name' in author])}")
    #         else:
    #             print("Authors: Not available")
    #         print(f"Year: {article.get('year')}")
    #         print(f"URL: {article.get('url')}")
    # else:
    #     print("No articles found via keyword search.")
