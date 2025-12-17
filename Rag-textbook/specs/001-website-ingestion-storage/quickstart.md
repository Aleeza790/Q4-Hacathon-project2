# Quickstart

## Prerequisites

- Python 3.11
- `uv` package manager
- Access to a Qdrant instance
- A Cohere API key

## Setup

1.  Create a `.env` file in the `backend` directory with the following content:

    ```
    COHERE_API_KEY=...
    QDRANT_URL=...
    QDRANT_API_KEY=...
    ```

2.  Install the dependencies:

    ```bash
    cd backend
    uv pip install -r requirements.txt
    ```

## Running the script

To run the ingestion pipeline, execute the following command:

```bash
python main.py --url <base-url-of-docusaurus-site>
```
