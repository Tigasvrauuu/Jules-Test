import pytest
from unittest.mock import patch, MagicMock
from app.search_client import SearchClient
import requests # For requests.exceptions.RequestException

# --- Fixtures ---

@pytest.fixture
def mock_sentence_transformer_model_instance(): # Renamed fixture definition
    """Mocks the SentenceTransformer model."""
    mock_model = MagicMock(name="SentenceTransformerInstanceMock")
    # The .encode attribute will also be a MagicMock by default.
    # We can configure its side_effect or return_value in specific tests if needed.
    return mock_model

@pytest.fixture
@patch('app.search_client.SentenceTransformer')
def search_client_instance(mock_sentence_transformer_class, mock_sentence_transformer_model_instance):
    """Provides a SearchClient instance with a mocked SentenceTransformer."""
    # Make the SentenceTransformer class return our specific mock_model instance
    mock_sentence_transformer_class.return_value = mock_sentence_transformer_model_instance
    client = SearchClient(api_url="http://fakeapi.com")
    # Ensure the model attribute is our specific mock
    client.model = mock_sentence_transformer_model_instance
    return client

@pytest.fixture
def mock_requests_get():
    """Fixture to mock requests.get."""
    with patch('app.search_client.requests.get') as mock_get:
        yield mock_get

# --- Test Cases for _keyword_search ---

def test_keyword_search_success(search_client_instance, mock_requests_get):
    """Test successful keyword search."""
    mock_response = MagicMock()
    mock_response.json.return_value = {"data": [{"paperId": "1", "title": "Test Paper 1"}]}
    mock_response.raise_for_status.return_value = None # Simulate no HTTP error
    mock_requests_get.return_value = mock_response

    results = search_client_instance._keyword_search("test query", "title", 1)

    assert len(results) == 1
    assert results[0]["title"] == "Test Paper 1"
    mock_requests_get.assert_called_once_with(
        "http://fakeapi.com/paper/search",
        params={"query": "test query", "fields": "title", "limit": 1}
    )

def test_keyword_search_api_error(search_client_instance, mock_requests_get):
    """Test keyword search when API returns an error status."""
    mock_requests_get.side_effect = requests.exceptions.RequestException("API is down")

    results = search_client_instance._keyword_search("test query", "title", 1)
    assert results == []

def test_keyword_search_json_decode_error(search_client_instance, mock_requests_get):
    """Test keyword search with invalid JSON response."""
    mock_response = MagicMock()
    mock_response.json.side_effect = ValueError("Invalid JSON")
    mock_response.raise_for_status.return_value = None
    mock_requests_get.return_value = mock_response

    results = search_client_instance._keyword_search("test query", "title", 1)
    assert results == []

def test_keyword_search_no_data_key(search_client_instance, mock_requests_get):
    """Test keyword search when 'data' key is missing but 'papers' key exists."""
    mock_response = MagicMock()
    mock_response.json.return_value = {"papers": [{"paperId": "2", "title": "Test Paper 2"}]}
    mock_response.raise_for_status.return_value = None
    mock_requests_get.return_value = mock_response

    results = search_client_instance._keyword_search("test query", "title", 1)
    assert len(results) == 1
    assert results[0]["title"] == "Test Paper 2"

# --- Test Cases for search_articles (Semantic Search) ---

@patch('app.search_client.util.cos_sim') # Mock cosine similarity calculation
def test_search_articles_semantic_success(mock_cos_sim, search_client_instance, mock_requests_get, mock_sentence_transformer_model_instance): # Corrected fixture name
    """Test successful semantic search and re-ranking."""
    # Mock keyword search results
    keyword_results = [
        {"paperId": "1", "title": "Alpha Paper", "abstract": "Abstract for Alpha."},
        {"paperId": "2", "title": "Beta Paper", "abstract": "Abstract for Beta."},
    ]
    mock_response_keyword = MagicMock()
    mock_response_keyword.json.return_value = {"data": keyword_results}
    mock_response_keyword.raise_for_status.return_value = None
    mock_requests_get.return_value = mock_response_keyword

    # Mock SentenceTransformer encode calls
    dummy_tensor_mock = MagicMock(name="DummyTensor")

    # Configure mock_sentence_transformer's .encode attribute (which is already a MagicMock)
    def encode_side_effect(text_input, convert_to_tensor=False, show_progress_bar=False):
        if isinstance(text_input, str): # Query
            return dummy_tensor_mock # Query embedding
        else: # List of documents
            return dummy_tensor_mock # Article embeddings
    # mock_sentence_transformer is the client.model, which is a MagicMock itself.
    # So client.model.encode is also a MagicMock.
    search_client_instance.model.encode.side_effect = encode_side_effect

    # Mock cosine similarity util.cos_sim to return specific scores
    # Each score should be a mock that has an .item() method
    mock_score_alpha = MagicMock(name="ScoreAlpha")
    mock_score_alpha.item.return_value = 0.9
    mock_score_beta = MagicMock(name="ScoreBeta")
    mock_score_beta.item.return_value = 0.5

    mock_similarity_tensor_output = MagicMock(name="SimilarityTensorOutput")
    # This mock represents the tensor that is output by cos_sim, e.g. tensor([[0.9, 0.5]])
    # When indexed (e.g., [0]), it should give an iterable of these score mocks.
    mock_similarity_tensor_output.__getitem__.return_value = [mock_score_alpha, mock_score_beta]
    mock_cos_sim.return_value = mock_similarity_tensor_output

    results = search_client_instance.search_articles("test query", limit=2, semantic_rerank_limit=2)

    assert len(results) == 2
    assert results[0]["title"] == "Alpha Paper" # Alpha should be first due to higher score
    assert results[1]["title"] == "Beta Paper"
    assert 'semantic_score' in results[0]
    assert results[0]['semantic_score'] == 0.9

    # Check calls
    assert mock_requests_get.call_count == 1 # For keyword search
    search_client_instance.model.encode.assert_any_call("test query", convert_to_tensor=True)
    search_client_instance.model.encode.assert_any_call(
        ["Alpha Paper Abstract for Alpha.", "Beta Paper Abstract for Beta."],
        convert_to_tensor=True,
        show_progress_bar=True
    )
    mock_cos_sim.assert_called_once_with(dummy_tensor_mock, dummy_tensor_mock)


def test_search_articles_no_model_fallback_to_keyword(mock_requests_get):
    """Test that search_articles falls back to keyword search if model fails to load."""
    # Setup SearchClient so that self.model is None
    with patch('app.search_client.SentenceTransformer', side_effect=Exception("Model load failed")):
        client_no_model = SearchClient(api_url="http://fakeapi.com")
    assert client_no_model.model is None # Ensure model is None

    mock_response = MagicMock()
    mock_response.json.return_value = {"data": [{"paperId": "3", "title": "Keyword Fallback Paper"}]}
    mock_response.raise_for_status.return_value = None
    mock_requests_get.return_value = mock_response

    results = client_no_model.search_articles("fallback query", limit=1)

    assert len(results) == 1
    assert results[0]["title"] == "Keyword Fallback Paper"
    mock_requests_get.assert_called_once() # Only keyword search should be called


def test_search_articles_no_initial_keyword_results(search_client_instance, mock_requests_get):
    """Test semantic search when initial keyword search yields no results."""
    mock_response_keyword = MagicMock()
    mock_response_keyword.json.return_value = {"data": []} # No results from keyword search
    mock_response_keyword.raise_for_status.return_value = None
    mock_requests_get.return_value = mock_response_keyword

    results = search_client_instance.search_articles("empty query", limit=1)
    assert results == []
    mock_requests_get.assert_called_once() # Keyword search called
    # search_client_instance.model is the SentenceTransformer mock instance
    # search_client_instance.model.encode is the MagicMock for the encode method
    search_client_instance.model.encode.assert_not_called() # Encoding should not happen


# --- Test Cases for get_related_articles ---

def test_get_related_articles_success(search_client_instance, mock_requests_get):
    """Test successful fetching of related articles."""
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "recommendedPapers": [{"paperId": "related1", "title": "Related Paper 1"}]
    }
    mock_response.raise_for_status.return_value = None
    mock_requests_get.return_value = mock_response

    results = search_client_instance.get_related_articles("source_paper_id", limit=1)

    assert len(results) == 1
    assert results[0]["title"] == "Related Paper 1"
    mock_requests_get.assert_called_once_with(
        "http://fakeapi.com/paper/source_paper_id/recommendations",
        params={"fields": "title,authors,year,url,paperId", "limit": 1}
    )

def test_get_related_articles_no_paper_id(search_client_instance):
    """Test get_related_articles with no paper_id provided."""
    results = search_client_instance.get_related_articles(None)
    assert results == []

def test_get_related_articles_api_error(search_client_instance, mock_requests_get):
    """Test get_related_articles when API returns an error."""
    mock_requests_get.side_effect = requests.exceptions.RequestException("API error")

    results = search_client_instance.get_related_articles("some_id")
    assert results == []

def test_get_related_articles_empty_recommendations(search_client_instance, mock_requests_get):
    """Test get_related_articles when API returns an empty list of recommendations."""
    mock_response = MagicMock()
    mock_response.json.return_value = {"recommendedPapers": []}
    mock_response.raise_for_status.return_value = None
    mock_requests_get.return_value = mock_response

    results = search_client_instance.get_related_articles("some_id")
    assert results == []


if __name__ == '__main__':
    pytest.main()
