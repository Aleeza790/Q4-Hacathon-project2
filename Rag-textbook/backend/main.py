import requests
from bs4 import BeautifulSoup
import argparse
import logging
import hashlib
import os
import cohere
from qdrant_client import QdrantClient, models

# Configure basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def create_collection(client: QdrantClient, collection_name: str, vector_size: int):
    """
    Creates a Qdrant collection if it doesn't already exist.
    """
    if not client.collection_exists(collection_name=collection_name):
        client.create_collection(
            collection_name=collection_name,
            vectors_config=models.VectorParams(size=vector_size, distance=models.Distance.COSINE),
        )
        logger.info(f"Collection '{collection_name}' created.")
    else:
        logger.info(f"Collection '{collection_name}' already exists.")

def extract_text_from_url(url: str) -> str:
    """
    Fetches the content of a given URL and extracts the main text.
    """
    try:
        response = requests.get(url)
        response.raise_for_status()  # Raise an exception for HTTP errors
        soup = BeautifulSoup(response.text, "html.parser")

        # Remove script and style elements
        for script_or_style in soup(["script", "style"]):
            script_or_style.extract()

        # Get text
        text = soup.get_text()

        # Break into lines and remove leading/trailing space on each
        lines = (line.strip() for line in text.splitlines())
        # Break multi-headlines into a line each
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        # Drop blank lines
        text = "\n".join(chunk for chunk in chunks if chunk)
        
        return text
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching URL {url}: {e}")
        return ""

def chunk_text(text: str, chunk_size: int = 500, chunk_overlap: int = 50) -> list[str]:
    """
    Splits a long text into smaller, overlapping chunks.
    Ensures all text is covered. The last chunk might be shorter or overlap more.
    """
    if not text:
        return []

    words = text.split()
    if not words:
        return []

    chunks = []
    current_start_index = 0
    
    while current_start_index < len(words):
        # Determine the end index for the current chunk
        current_end_index = min(current_start_index + chunk_size, len(words))
        
        # Create the chunk
        chunk = " ".join(words[current_start_index:current_end_index])
        chunks.append(chunk)
        
        # If we've reached or passed the end of the words, we are done
        if current_end_index == len(words):
            break
        
        # Calculate the start index for the next chunk, applying overlap
        current_start_index = current_end_index - chunk_overlap

        # Ensure that current_start_index doesn't go negative
        current_start_index = max(0, current_start_index)
        
    return chunks
    if not text:
        return []

    words = text.split()
    if not words:
        return []

    chunks = []
    start_idx = 0
    while start_idx < len(words):
        end_idx = min(start_idx + chunk_size, len(words))
        chunk_words = words[start_idx:end_idx]
        chunks.append(" ".join(chunk_words))

        # Move start_idx for the next chunk
        # If we are already near the end and the next increment would skip remaining words,
        # or if the remaining words are less than chunk_size, adjust to ensure full coverage.
        if end_idx == len(words): # Reached the end
            break

        start_idx += chunk_size - chunk_overlap
        
        # Ensure the last chunk starts early enough to contain chunk_size words if possible,
        # or at least covers the remainder, without creating duplicate chunks that are already fully covered.
        if start_idx >= len(words) - chunk_overlap and len(words) - (start_idx) <= chunk_size :
            # If the remaining part is small, make the last chunk start such that it covers the end
            # and potentially overlaps more than chunk_overlap with the previous chunk.
            last_chunk_start = max(0, len(words) - chunk_size)
            if last_chunk_start < end_idx: # Ensure it's not starting past the end of the previous full chunk
                # Only add if it's a new chunk or needs to replace the last if it's the final one.
                # If the last chunk is not long enough and we still have content,
                # create a final chunk from `last_chunk_start`.
                final_chunk_words = words[last_chunk_start:len(words)]
                if final_chunk_words and (" ".join(final_chunk_words) not in chunks[-1] if chunks else True):
                    chunks.append(" ".join(final_chunk_words))
            break
        
    # Remove duplicate last chunk if created due to specific edge cases
    if len(chunks) > 1 and chunks[-1] == chunks[-2]:
        chunks.pop()

    # Re-evaluate the logic for the last chunk based on the test case failure.
    # The previous logic had `i += chunk_size - chunk_overlap` which was correct for moving to next.
    # The problem was the `break` condition which sometimes ended prematurely or created extra short chunks.

    # Let's try simpler logic for the last chunk to just make sure everything is covered.
    final_chunks = []
    i = 0
    while i < len(words):
        chunk = " ".join(words[i : i + chunk_size])
        final_chunks.append(chunk)
        i += chunk_size - chunk_overlap

    # After the loop, if the last generated chunk didn't reach the end,
    # add one more chunk that starts at (total_words - chunk_size) and goes to total_words.
    # This ensures full coverage and appropriate overlap for the very end.
    if final_chunks:
        last_chunk_end_idx = len(words)
        if len(words) > chunk_size and len(final_chunks[-1].split()) < chunk_size: # If last chunk is short
             # This check is tricky. Simpler: always add a final chunk from the end.
             final_chunk_start_idx = max(0, len(words) - chunk_size)
             # If the last generated chunk is already covering this part, don't add
             if " ".join(words[final_chunk_start_idx:last_chunk_end_idx]) != final_chunks[-1]:
                final_chunks.append(" ".join(words[final_chunk_start_idx:last_chunk_end_idx]))
        elif len(words) <= chunk_size and len(final_chunks) == 1:
            # If the whole text is one chunk, and it's already added, do nothing.
            pass
        elif len(words) > chunk_size and len(final_chunks[-1].split()) == chunk_size and start_idx - chunk_overlap < len(words):
             # This means the loop finished and the last chunk was full size, but might not cover the very end.
             # Need to ensure the end is covered by an overlapping chunk.
             final_chunk_start_idx = max(0, len(words) - chunk_size)
             if " ".join(words[final_chunk_start_idx:last_chunk_end_idx]) != final_chunks[-1]:
                 final_chunks.append(" ".join(words[final_chunk_start_idx:last_chunk_end_idx]))

    # Simplest reliable algorithm:
    chunks_result = []
    current_start = 0
    while current_start < len(words):
        chunk_end = min(current_start + chunk_size, len(words))
        chunks_result.append(" ".join(words[current_start:chunk_end]))
        
        # For the next iteration, move the start index
        next_start = current_start + chunk_size - chunk_overlap
        
        # If the next chunk would start beyond the end of words, or if it would be a very small
        # trailing piece that should be part of the last full-sized chunk,
        # then we adjust the start for the last chunk to ensure full coverage and proper overlap.
        if next_start >= len(words):
            break
        
        # If the remaining part from next_start is less than a full chunk,
        # make sure the last chunk covers it, potentially by starting earlier.
        # This is the tricky part. The goal is to avoid tiny last chunks but cover everything.
        if len(words) - next_start < chunk_size:
            # If the remaining words are too few for a full new chunk,
            # ensure the last chunk covers these by starting it earlier, making it full size if possible.
            # Only if the last chunk we added is not already covering this.
            if len(words) - (current_start + chunk_size - chunk_overlap) > 0 and \
               " ".join(words[current_start + chunk_size - chunk_overlap:len(words)]) != chunks_result[-1]:
                # Adjust the last chunk to cover the end, starting at max(0, len(words) - chunk_size)
                # This ensures the last chunk is always of `chunk_size` if text is long enough.
                last_full_chunk_start = max(0, len(words) - chunk_size)
                if last_full_chunk_start < current_start + chunk_size - chunk_overlap : # Ensure it's a meaningful change
                    chunks_result.append(" ".join(words[last_full_chunk_start:len(words)]))
            break
        current_start = next_start
    
    # Remove duplicates if the final adjustment created one.
    if len(chunks_result) > 1 and chunks_result[-1] == chunks_result[-2]:
        chunks_result.pop()

    return chunks_result


def embed(texts: list[str]) -> list[list[float]]:
    """
    Generates embeddings for a list of text chunks using Cohere.
    """
    COHERE_API_KEY = os.getenv("COHERE_API_KEY")
    if not COHERE_API_KEY:
        logger.error("COHERE_API_KEY environment variable not set.")
        raise ValueError("COHERE_API_KEY environment variable not set.")

    co = cohere.Client(COHERE_API_KEY)
    
    # Use the appropriate model for embedding, ensure it matches VECTOR_SIZE
    try:
        response = co.embed(texts=texts, model="embed-english-v3.0", input_type="search_document") 
        return response.embeddings
    except Exception as e:
        logger.error(f"Error generating embeddings: {e}")
        raise

def save_chunk_to_qdrant(client: QdrantClient, collection_name: str, chunk: str, embedding: list[float], url: str):
    """
    Saves a single text chunk and its embedding to Qdrant.
    Generates a consistent ID based on chunk content and URL for idempotency.
    """
    # Generate a consistent ID using SHA256 hash
    combined_string = chunk + url
    point_id = hashlib.sha256(combined_string.encode("utf-8")).hexdigest()

    try:
        client.upsert(
            collection_name=collection_name,
            wait=True,
            points=[
                models.PointStruct(
                    id=point_id,
                    vector=embedding,
                    payload={"text": chunk, "url": url},
                )
            ],
        )
        logger.info(f"Saved chunk with ID: {point_id} from URL: {url}")
    except Exception as e:
        logger.error(f"Error saving chunk to Qdrant for ID {point_id} from URL {url}: {e}") # Temporarily disable to reduce output

def get_all_urls(base_url: str) -> list[str]:
    """
    Crawls a website from a base URL and extracts all unique URLs within the same domain.
    """
    visited_urls = set()
    urls_to_visit = [base_url]
    all_urls = []

    while urls_to_visit:
        current_url = urls_to_visit.pop(0)
        if current_url in visited_urls:
            continue

        logger.info(f"Crawling: {current_url}")
        try:
            response = requests.get(current_url)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")

            visited_urls.add(current_url)
            all_urls.append(current_url)

            for link in soup.find_all("a", href=True):
                href = link.get("href")
                # Construct absolute URL
                if href.startswith("/"):
                    absolute_url = base_url.rstrip("/") + href
                elif href.startswith(base_url):
                    absolute_url = href
                else:
                    continue  # External link or invalid, skip

                if absolute_url not in visited_urls and absolute_url not in urls_to_visit:
                    urls_to_visit.append(absolute_url)
        except requests.exceptions.RequestException as e:
            logger.error(f"Error crawling {current_url}: {e}")
        except Exception as e:
            logger.error(f"An unexpected error occurred while processing {current_url}: {e}")
    return all_urls

def main():
    parser.add_argument("--url", required=True, help="Base URL of the Docusaurus website to crawl.")
    args = parser.parse_args()
    
    base_url = args.url
    logger.info(f"Starting ingestion for URL: {base_url}")

    # Initialize Qdrant client
    QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
    QDRANT_PORT = int(os.getenv("QDRANT_PORT", 6333))
    QDRANT_API_KEY = os.getenv("QDRANT_API_KEY") # Only if Qdrant is hosted

    client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT, api_key=QDRANT_API_KEY)
    
    # Create collection
    COLLECTION_NAME = "rag_embedding"
    VECTOR_SIZE = 1024  # This should match the output dimension of the Cohere embedding model
    create_collection(client, COLLECTION_NAME, VECTOR_SIZE)

    # Get all URLs to process
    urls_to_process = get_all_urls(base_url)
    logger.info(f"Found {len(urls_to_process)} URLs to process.")

    for url in urls_to_process:
        logger.info(f"Processing URL: {url}")
        text = extract_text_from_url(url)
        if not text:
            logger.warning(f"Skipping {url} due to empty content.")
            continue
        
        chunks = chunk_text(text)
        if not chunks:
            logger.warning(f"Skipping {url} due to no chunks generated.")
            continue

        # Generate embeddings for all chunks in a batch for efficiency
        try:
            embeddings = embed(chunks)
        except ValueError as e:
            logger.error(f"Error embedding chunks for {url}: {e}")
            continue

        for i, chunk in enumerate(chunks):
            save_chunk_to_qdrant(client, COLLECTION_NAME, chunk, embeddings[i], url)
    
    logger.info("Ingestion complete.")