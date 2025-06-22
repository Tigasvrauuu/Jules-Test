import pytest
from unittest.mock import MagicMock, patch
from app.ai_features import Summarizer

# Mock the pipeline from transformers
@pytest.fixture
def mock_pipeline():
    mock_pipe = MagicMock()
    # Configure it to return a list of dicts, like the actual pipeline
    mock_pipe.return_value = [{'summary_text': 'This is a mock summary.'}]
    return mock_pipe

@pytest.fixture
@patch('app.ai_features.AutoTokenizer.from_pretrained')
@patch('app.ai_features.AutoModelForSeq2SeqLM.from_pretrained')
@patch('app.ai_features.pipeline')
def summarizer_instance(mock_pipeline_func, mock_model_func, mock_tokenizer_func, mock_pipeline):
    """
    Provides a Summarizer instance with a mocked pipeline.
    The mock_pipeline fixture (MagicMock instance) is what pipeline() will return.
    """
    mock_tokenizer_func.return_value = MagicMock() # Mock tokenizer object
    mock_model_func.return_value = MagicMock() # Mock model object
    mock_pipeline_func.return_value = mock_pipeline # The pipeline() call returns our MagicMock pipeline object

    summarizer = Summarizer(model_name="test-model")
    # Ensure the pipeline attribute of the summarizer is the MagicMock instance
    summarizer.summarization_pipeline = mock_pipeline
    return summarizer

def test_summarizer_initialization_success(summarizer_instance, mock_pipeline):
    """Test that Summarizer initializes and its pipeline is the mocked one."""
    assert summarizer_instance is not None
    assert summarizer_instance.summarization_pipeline is mock_pipeline
    # Check that the mocked pipeline was called during init (by transformers.pipeline)
    # This depends on how you structure the fixture. If pipeline() itself is patched to return mock_pipeline,
    # then this check makes sense.
    # For the current fixture setup, pipeline() is called with model and tokenizer,
    # and the summarizer.summarization_pipeline is directly set.
    # So, we check if the pipeline object is our mock.
    assert summarizer_instance.summarization_pipeline is mock_pipeline


@patch('app.ai_features.AutoTokenizer.from_pretrained', side_effect=Exception("Model load error"))
@patch('app.ai_features.AutoModelForSeq2SeqLM.from_pretrained', side_effect=Exception("Model load error"))
@patch('app.ai_features.pipeline', side_effect=Exception("Pipeline creation error"))
def test_summarizer_initialization_failure(mock_pipeline_func, mock_model_func, mock_tokenizer_func):
    """Test that Summarizer handles initialization failure gracefully."""
    summarizer = Summarizer(model_name="failing-model")
    assert summarizer.summarization_pipeline is None

def test_summarize_text_valid_input(summarizer_instance, mock_pipeline):
    """Test summarize_text with valid input."""
    text = "This is a long piece of text to be summarized."
    summary = summarizer_instance.summarize_text(text)
    assert summary == "This is a mock summary."
    # Check that the mocked pipeline was called with the correct text and default args
    mock_pipeline.assert_called_once_with(
        [text],
        max_length=150,
        min_length=30,
        do_sample=False,
        truncation=True
    )

def test_summarize_text_custom_lengths(summarizer_instance, mock_pipeline):
    """Test summarize_text with custom max/min lengths."""
    text = "Another text for summarization."
    summary = summarizer_instance.summarize_text(text, max_length=50, min_length=10)
    assert summary == "This is a mock summary."
    mock_pipeline.assert_called_once_with(
        [text],
        max_length=50,
        min_length=10,
        do_sample=False,
        truncation=True
    )

def test_summarize_text_empty_input(summarizer_instance):
    """Test summarize_text with empty string input."""
    summary = summarizer_instance.summarize_text("")
    assert summary == "Error: Input text is empty or invalid."

def test_summarize_text_whitespace_input(summarizer_instance):
    """Test summarize_text with input containing only whitespace."""
    summary = summarizer_instance.summarize_text("   \n   ")
    assert summary == "Error: Input text is empty or invalid."

def test_summarize_text_pipeline_not_available():
    """Test summarize_text when the pipeline hasn't been initialized."""
    summarizer = Summarizer(model_name="test-model") # Standard init
    summarizer.summarization_pipeline = None # Simulate failed init
    summary = summarizer.summarize_text("Some text.")
    assert summary == "Error: Summarization pipeline not available."

def test_summarize_text_pipeline_call_exception(summarizer_instance, mock_pipeline):
    """Test summarize_text when the pipeline call raises an exception."""
    mock_pipeline.side_effect = Exception("Pipeline runtime error")
    text = "This text will cause a pipeline error."
    summary = summarizer_instance.summarize_text(text)
    assert summary == "Error: Failed to generate summary."
    mock_pipeline.assert_called_once_with(
        [text],
        max_length=150,
        min_length=30,
        do_sample=False,
        truncation=True
    )

def test_summarize_text_too_short_exception(summarizer_instance, mock_pipeline):
    """Test summarize_text when pipeline raises an error containing 'too short'."""
    mock_pipeline.side_effect = Exception("Input is too short after tokenization.")
    text = "Short."
    summary = summarizer_instance.summarize_text(text)
    assert summary == "Input text is too short to generate a meaningful summary after tokenization."
    mock_pipeline.assert_called_once_with(
        [text],
        max_length=150,
        min_length=30,
        do_sample=False,
        truncation=True
    )

if __name__ == '__main__':
    pytest.main()
