import os
import re
import requests
from dotenv import load_dotenv

load_dotenv()

class SearchClient:
    """
    A client to interact with the Brave Search API for general web searches,
    with special handling for file type requests.
    """
    SUPPORTED_FILE_TYPES = ['pdf', 'epub', 'mobi', 'doc', 'docx', 'ppt', 'pptx', 'xls', 'xlsx']

    def __init__(self):
        """
        Initializes the SearchClient and retrieves the API key from environment variables.
        """
        self.api_key = os.getenv("BRAVE_API_KEY")
        self.base_url = "https://api.search.brave.com/res/v1/web/search"
        if not self.api_key or self.api_key == "YOUR_API_KEY":
            print("Warning: BRAVE_API_KEY is not set or is a placeholder.")

    def _parse_query_for_filetype(self, query: str):
        """
        Parses the query to find a file type specifier.
        Returns the cleaned query and the found file type.
        """
        # Regex to find "filetype:pdf" or just "pdf" as a whole word, case-insensitive
        file_types_pattern = "|".join(self.SUPPORTED_FILE_TYPES)
        pattern = re.compile(fr'(?:filetype:|\b)({file_types_pattern})\b', re.IGNORECASE)

        match = pattern.search(query)
        if match:
            file_type = match.group(1).lower()
            # Remove the filetype specifier from the query to get better search results
            cleaned_query = pattern.sub('', query).strip()
            # If the query becomes empty, use the original (e.g., query was just "pdf")
            return cleaned_query if cleaned_query else query, file_type

        return query, None

    def search(self, query: str, limit: int = 20): # Increased limit to find more potential files
        """
        Performs a web search using the Brave Search API. If a file type is
        specified in the query, it prioritizes results linking to that file type.

        Args:
            query (str): The search query.
            limit (int): The maximum number of results to aim for.

        Returns:
            list: A list of search result dictionaries, or an empty list if an error occurs.
        """
        if not self.api_key or self.api_key == "YOUR_API_KEY":
            print("Error: Brave Search API key is missing. Cannot perform search.")
            return []

        cleaned_query, requested_file_type = self._parse_query_for_filetype(query)

        headers = {
            "Accept": "application/json",
            "X-Subscription-Token": self.api_key,
        }
        params = {
            "q": cleaned_query,
            "count": limit,
        }

        try:
            response = requests.get(self.base_url, headers=headers, params=params)
            response.raise_for_status()
            data = response.json()
            results = data.get("web", {}).get("results", [])

            # Format and filter results
            matching_files = []
            other_results = []

            for res in results:
                url = res.get("url", "")
                result_item = {
                    "title": res.get("title", "No Title"),
                    "url": url,
                    "snippet": res.get("description", "No snippet available."),
                }

                if requested_file_type and url.lower().endswith(f'.{requested_file_type}'):
                    matching_files.append(result_item)
                else:
                    other_results.append(result_item)

            # Return prioritized list: matching files first, then the rest
            return matching_files + other_results

        except requests.exceptions.RequestException as e:
            print(f"Error calling Brave Search API: {e}")
            return []
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            return []
