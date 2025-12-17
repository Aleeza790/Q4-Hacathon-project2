import pytest
from unittest.mock import patch, MagicMock
from backend.main import main, create_collection
import os
from qdrant_client import models

# Define a dummy Cohere API key for testing
DUMMY_COHERE_API_KEY = "dummy_cohere_api_key"

# Mock the QdrantClient for in-memory testing
@pytest.fixture
def mock_qdrant_client():
    with patch("backend.main.QdrantClient") as MockClient:
        mock_client_instance = MockClient.return_value
        # Mock methods that are called
        mock_client_instance.collection_exists.return_value = False
        mock_client_instance.create_collection.return_value = None
        mock_client_instance.upsert.return_value = None
        yield mock_client_instance

# Mock the Cohere client and its embed method
@pytest.fixture
def mock_cohere_client():
    with patch("backend.main.cohere.Client") as MockCohereClient:
        mock_cohere_instance = MockCohereClient.return_value
        # Mock the embed method to return a list of dummy embeddings matching the input texts length
        def mock_embed_side_effect(texts, model, input_type):
            return MagicMock(embeddings=[[0.1, 0.2, 0.3]] * len(texts))
        mock_cohere_instance.embed.side_effect = mock_embed_side_effect
        yield mock_cohere_instance

# Mock requests.get to simulate web crawling
@pytest.fixture
def mock_requests_get():
    with patch("backend.main.requests.get") as mock_get:
        responses = {
            "http://example.com": MagicMock(status_code=200, text="<html><body><a href='http://example.com/page1'>Page 1</a><a href='http://example.com/page2'>Page 2</a></body></html>"),
            "http://example.com/page1": MagicMock(status_code=200, text="<html><body><h1>Page 1 Content</h1><p>Some text for page 1.</p></body></html>"),
            "http://example.com/page2": MagicMock(status_code=200, text="<html><body><h1>Page 2 Content</h1><p>Some text for page 2.</p></body></html>"),
        }
        mock_get.side_effect = lambda url: responses.get(url, MagicMock(status_code=404, text="Not Found for " + url))
        yield mock_get

def test_full_pipeline_single_url(mock_qdrant_client, mock_cohere_client, mock_requests_get):
    # Set dummy environment variables for the test
    os.environ["COHERE_API_KEY"] = DUMMY_COHERE_API_KEY
    os.environ["QDRANT_HOST"] = "mock_host"
    os.environ["QDRANT_PORT"] = "1234"
    os.environ["QDRANT_API_KEY"] = "mock_api_key"

    # Define a test URL
    test_url = "http://example.com"

    # Call the main function with the test URL
    main_args = ["--url", test_url]
    with patch("sys.argv", ["main.py"] + main_args):
        main()

    # Assertions
    # 1. Check if Qdrant collection was created
    mock_qdrant_client.create_collection.assert_called_once_with(
        collection_name="rag_embedding",
        vectors_config=models.VectorParams(size=1024, distance=models.Distance.COSINE)
    )

    # 2. Check if embed was called (should be called for each URL processed)
    assert mock_cohere_client.embed.call_count == 3
    
    # 3. Check if upsert was called with expected number of points
    # Each page gets 1 chunk (due to short mock text and default chunk_size), so 3 URLs * 1 chunk/URL = 3 upserts
    assert mock_qdrant_client.upsert.call_count == 3

    # Verify upsert calls (example for one call)
    # The actual content of the chunks will depend on chunk_text logic.
    # Here, we just check the number of calls.

    # Clean up environment variables
    del os.environ["COHERE_API_KEY"]
    del os.environ["QDRANT_HOST"]
    del os.environ["QDRANT_PORT"]
    del os.environ["QDRANT_API_KEY"]

def test_full_pipeline_idempotency(mock_qdrant_client, mock_cohere_client, mock_requests_get):
    # Set dummy environment variables for the test
    os.environ["COHERE_API_KEY"] = DUMMY_COHERE_API_KEY
    os.environ["QDRANT_HOST"] = "mock_host"
    os.environ["QDRANT_PORT"] = "1234"
    os.environ["QDRANT_API_KEY"] = "mock_api_key"

    # Define a test URL
    test_url = "http://example.com"

    # First run of the pipeline
    main_args = ["--url", test_url]
    with patch("sys.argv", ["main.py"] + main_args):
        main()

    # Assertions for the first run
    assert mock_qdrant_client.upsert.call_count == 3

    # Reset the mock to count calls for the second run
    mock_qdrant_client.upsert.reset_mock()

    # Second run of the pipeline
    with patch("sys.argv", ["main.py"] + main_args):
        main()
    
    # Assertions for the second run
    # Expect the same number of upsert calls as the first run, implying idempotency
    assert mock_qdrant_client.upsert.call_count == 3

    # Clean up environment variables
    del os.environ["COHERE_API_KEY"]
    del os.environ["QDRANT_HOST"]
    del os.environ["QDRANT_PORT"]
    del os.environ["QDRANT_API_KEY"]

