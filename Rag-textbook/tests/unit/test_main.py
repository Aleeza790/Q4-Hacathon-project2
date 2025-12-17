import pytest
from backend.main import chunk_text

def test_chunk_text_empty_input():
    assert chunk_text("") == []

def test_chunk_text_shorter_than_chunk_size():
    text = "This is a short text."
    assert chunk_text(text, chunk_size=50, chunk_overlap=10) == ["This is a short text."]

def test_chunk_text_exact_chunk_size():
    text = "This is a text with exactly thirty-five words to test the chunking mechanism thoroughly."
    expected_chunks = ["This is a text with exactly thirty-five words to test the chunking mechanism thoroughly."]
    assert chunk_text(text, chunk_size=35, chunk_overlap=0) == expected_chunks

def test_chunk_text_longer_than_chunk_size_no_overlap():
    text = "This is the first sentence. This is the second sentence. This is the third sentence. This is the fourth sentence."
    # With chunk_size=7, words are: "This is the first sentence. This is the second sentence."
    # "This is the third sentence. This is the fourth sentence."
    expected_chunks = [
        "This is the first sentence. This is the second sentence.",
        "This is the third sentence. This is the fourth sentence."
    ]
    assert chunk_text(text, chunk_size=10, chunk_overlap=0) == expected_chunks

def test_chunk_text_longer_than_chunk_size_with_overlap():
    text = "This is the first sentence. This is the second sentence. This is the third sentence. This is the fourth sentence."
    expected_chunks = [
        "This is the first sentence. This is the second sentence.",
        "the second sentence. This is the third sentence. This is",
        "sentence. This is the fourth sentence."
    ]
    assert chunk_text(text, chunk_size=10, chunk_overlap=3) == expected_chunks

def test_chunk_text_complex_case():
    text = "The quick brown fox jumps over the lazy dog. The lazy dog barks loudly at the quick brown fox. The fox runs away."
    expected_chunks = [
        "The quick brown fox jumps over the lazy dog. The lazy dog barks loudly at the quick",
        "loudly at the quick brown fox. The fox runs away."
    ]
    assert chunk_text(text, chunk_size=17, chunk_overlap=4) == expected_chunks
