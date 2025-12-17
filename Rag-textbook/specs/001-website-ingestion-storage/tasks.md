# Actionable Tasks for: Website Ingestion, Embedding, and Vector Storage

**Branch**: `001-website-ingestion-storage` | **Date**: 2025-12-17 | **Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)

This document outlines the development tasks required to implement the feature. Tasks are organized by user story, ensuring that each story can be developed and tested independently.

## Phase 1: Setup

- [X] T001 Create `backend` directory.
- [X] T002 Create `tests/integration` and `tests/unit` directories.
- [X] T003 Create `backend/main.py`.
- [X] T004 Create `tests/integration/test_main.py`.
- [X] T005 Create `tests/unit/test_main.py`.
- [X] T006 Initialize `uv` project in `backend` directory and create `requirements.txt`.
- [X] T007 Add `requests`, `beautifulsoup4`, `cohere`, `qdrant-client` to `backend/requirements.txt`.

## Phase 2: Foundational Tasks

- [X] T008 Implement basic argument parsing in `backend/main.py` to accept a URL.
- [X] T009 Set up Qdrant client and collection creation logic in `backend/main.py` (`create_collection` function with name `rag_embedding`).

## Phase 3: User Story 1 - Ingest and process a single URL

**Goal**: A backend engineer needs to ingest a single chapter of the book to test the pipeline.
**Independent Test**: This can be tested by providing a single URL to the ingestion script and verifying that the content is correctly extracted, chunked, and stored in the vector database.

- [X] T010 [US1] Implement `extract_text_from_url` function in `backend/main.py` to fetch and parse a single URL.
- [X] T011 [US1] Implement `chunk_text` function in `backend/main.py`.
- [X] T012 [US1] Implement `embed` function in `backend/main.py` to generate embeddings for text chunks.
- [X] T013 [US1] Implement `save_chunk_to_qdrant` function in `backend/main.py`.
- [X] T014 [US1] Write unit tests for `chunk_text` function in `tests/unit/test_main.py`.

## Phase 4: User Story 2 - Crawl and process all URLs

**Goal**: A backend engineer needs to ingest the entire book content automatically.
**Independent Test**: This can be tested by providing the base URL of the GitHub Pages site and verifying that all pages are crawled and their content is ingested.

- [X] T015 [US2] Implement `get_all_urls` function in `backend/main.py` to crawl the site.
- [X] T016 [US2] Update `main` function in `backend/main.py` to orchestrate the crawling and ingestion process.
- [X] T017 [US2] Write integration test in `tests/integration/test_main.py` to test the full pipeline for a single URL.

## Phase 5: User Story 4 - Ensure the pipeline is rerunnable

**Goal**: The book content may be updated, and the pipeline needs to be rerun to ingest the changes without creating duplicate data.
**Independent Test**: This can be tested by running the ingestion pipeline twice on the same set of URLs and verifying that the number of entries in the vector database does not increase on the second run.

- [X] T018 [US4] Add logic to `save_chunk_to_qdrant` in `backend/main.py` to check for existing content before inserting.
- [X] T019 [US4] Write integration test in `tests/integration/test_main.py` to verify idempotency.

## Phase 6: Polish & Cross-Cutting Concerns

- [X] T020 Add logging to all functions in `backend/main.py`.
- [X] T021 Add error handling for API calls and other potential failures in `backend/main.py`.
- [X] T022 Add a README.md to the `backend` directory with instructions on how to run the script.

## Dependencies

- User Story 2 depends on User Story 1.
- User Story 4 depends on User Story 1.

## Parallel Execution

- T010, T011, T012, T013 can be developed in parallel.
- T015 can be developed in parallel with US1 tasks.

## Implementation Strategy

The implementation will follow a phased approach, starting with the MVP (User Story 1), which allows ingesting a single page. Subsequent user stories will build upon this foundation to add crawling and idempotency. This approach ensures that we have a working, testable product at each stage of development.
