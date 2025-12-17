# Website Ingestion and Vector Storage Backend

This Python script ingests content from a Docusaurus website, processes it, and stores it in a Qdrant vector database for a RAG (Retrieval Augmented Generation) chatbot.

## Prerequisites

- Python 3.11
- `uv` package manager (installed globally or accessible)
- Access to a Qdrant instance (can be local or hosted)
- A Cohere API key

## Setup

1.  **Clone the repository (if you haven't already):**
    ```bash
    git clone <repository-url>
    cd <repository-directory>/backend
    ```

2.  **Create a `.env` file:**
    In the `backend` directory, create a file named `.env` with the following content. Replace the placeholder values with your actual credentials and Qdrant instance details.
    ```
    COHERE_API_KEY=your_cohere_api_key_here
    QDRANT_HOST=your_qdrant_host_or_ip # e.g., localhost
    QDRANT_PORT=your_qdrant_port # e.g., 6333
    QDRANT_API_KEY=your_qdrant_api_key_if_hosted # Only if Qdrant is hosted and requires an API key
    ```

3.  **Create a virtual environment and install dependencies:**
    Navigate to the `backend` directory and run:
    ```bash
    uv venv
    uv pip install -r requirements.txt
    ```
    This will create a `.venv` directory and install all necessary Python packages.

## Running the Script

To ingest content from a Docusaurus website, execute the `main.py` script with the `--url` argument pointing to the base URL of the website.

**Example:**
```bash
# Activate the virtual environment
.\.venv\Scripts\Activate.ps1 # On Windows PowerShell
# source ./.venv/bin/activate # On Linux/macOS bash/zsh

python main.py --url https://q4-hackathon-1.vercel.app/
```
(Replace `https://q4-hackathon-1.vercel.app/` with the actual base URL of the Docusaurus site you wish to ingest.)

The script will crawl the provided base URL, extract text from linked pages, chunk the text, generate embeddings using Cohere, and store them in the configured Qdrant instance. Logging messages will be printed to the console indicating the progress.

## Testing

To run the unit and integration tests for this backend, first ensure your virtual environment is activated and dependencies are installed (as per the Setup section). Then, from the project root directory, execute:

```bash
# For unit tests
.\backend\.venv\Scripts\python.exe -m pytest tests/unit/test_main.py

# For integration tests
.\backend\.venv\Scripts\python.exe -m pytest tests/integration/test_main.py
```
(Adjust the path to `python.exe` and `pytest` according to your operating system if you are not using Windows PowerShell. On Linux/macOS, it might be `backend/.venv/bin/python`.)
