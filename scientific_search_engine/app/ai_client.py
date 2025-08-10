import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class AIClient:
    """
    A client for handling AI-powered features using the Brave Search API's
    OpenAI-compatible chat endpoint.
    """
    def __init__(self):
        """
        Initializes the AIClient, setting up the connection to the Brave API.
        """
        self.api_key = os.getenv("BRAVE_API_KEY")
        if not self.api_key or self.api_key == "YOUR_API_KEY":
            print("Warning: BRAVE_API_KEY is not set or is a placeholder.")
            self.client = None
        else:
            self.client = OpenAI(
                api_key=self.api_key,
                base_url="https://api.search.brave.com/res/v1",
            )

    def get_ai_overview(self, query: str):
        """
        Generates an AI-powered overview for a given search query.

        Args:
            query (str): The user's search query.

        Returns:
            str: The AI-generated summary, or an error message if something went wrong.
        """
        if not self.client:
            return "AI Client is not configured. Please check your BRAVE_API_KEY."

        try:
            completions = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": query,
                    }
                ],
                model="brave-pro",
                stream=False, # For this implementation, a single response is better
            )
            return completions.choices[0].message.content.strip()
        except Exception as e:
            print(f"Error calling Brave Chat API: {e}")
            return f"An error occurred while generating the AI overview: {e}"
