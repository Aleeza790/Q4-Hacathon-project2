# Feature Specification: Website Ingestion, Embedding, and Vector Storage

**Feature Branch**: `001-website-ingestion-storage`  
**Created**: 2025-12-17
**Status**: Draft  
**Input**: User description: "Website Ingestion, Embedding, and Vector Storage ## Goal Prepare book content for the RAG chatbot by crawling deployed GitHub Pages URLs, extracting text, generating Cohere embeddings, and storing them in Qdrant. ## Target Users - Backend engineers building RAG pipelines - AI agents querying book content ## Success Criteria - All book URLs processed - Clean, chunked text with metadata (ID, URL, section) - Embeddings stored in Qdrant and retrievable - Pipeline rerunnable without duplicating data"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Ingest and process a single GitHub Pages URL (Priority: P1)

A backend engineer needs to ingest a single chapter of the book to test the pipeline.

**Why this priority**: This is the core functionality of the ingestion pipeline and a prerequisite for ingesting the entire book.

**Independent Test**: This can be tested by providing a single URL to the ingestion script and verifying that the content is correctly extracted, chunked, and stored in the vector database.

**Acceptance Scenarios**:

1. **Given** a valid GitHub Pages URL, **When** the ingestion process is run, **Then** the text content is extracted, chunked, and stored with metadata (ID, URL, section).
2. **Given** an invalid or broken URL, **When** the ingestion process is run, **Then** the system logs an error and does not store any data for that URL.

---

### User Story 2 - Crawl and process all URLs from a GitHub Pages site (Priority: P2)

A backend engineer needs to ingest the entire book content automatically.

**Why this priority**: This is necessary to make the entire book's content available to the RAG chatbot.

**Independent Test**: This can be tested by providing the base URL of the GitHub Pages site and verifying that all pages are crawled and their content is ingested.

**Acceptance Scenarios**:

1. **Given** a base GitHub Pages URL, **When** the crawler is run, **Then** all linked pages within the same domain are discovered and their content is ingested.
2. **Given** a page with no links, **When** the crawler is run, **Then** only that page's content is ingested.

---

### User Story 3 - Generate and store embeddings (Priority: P3)

The RAG chatbot needs to be able to search the book content semantically.

**Why this priority**: This enables the core search functionality of the chatbot.

**Independent Test**: This can be tested by taking a sample of chunked text and verifying that embeddings are generated via the Cohere API and stored correctly in Qdrant.

**Acceptance Scenarios**:

1. **Given** chunked text from an ingested page, **When** the embedding process is run, **Then** Cohere embeddings are generated for each chunk.
2. **Given** the generated embeddings, **When** the storage process is run, **Then** the embeddings are stored in the Qdrant collection, linked to their respective text chunks.

---

### User Story 4 - Ensure the pipeline is rerunnable (Priority: P4)

The book content may be updated, and the pipeline needs to be rerun to ingest the changes without creating duplicate data.

**Why this priority**: This ensures data integrity and allows for easy maintenance of the book's content.

**Independent Test**: This can be tested by running the ingestion pipeline twice on the same set of URLs and verifying that the number of entries in the vector database does not increase on the second run.

**Acceptance Scenarios**:

1. **Given** that the ingestion pipeline has been successfully run once, **When** the pipeline is run a second time with the same input URLs, **Then** no new data is added to the Qdrant collection for the unchanged pages.
2. **Given** that a page has been updated since the last run, **When** the pipeline is run again, **Then** the existing entry for that page is updated with the new content and embeddings.

### Edge Cases

- What happens when a page is very large (e.g., > 1MB of text)?
- How does the system handle different text encodings?
- What is the behavior if the Cohere or Qdrant APIs are temporarily unavailable?
- What happens if a page contains no textual content (e.g., only images or code samples)?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST be able to crawl a GitHub Pages website starting from a given base URL.
- **FR-002**: The system MUST extract the main textual content from each crawled HTML page, ignoring navigation, headers, and footers.
- **FR-003**: The system MUST chunk the extracted text into smaller, semantically meaningful pieces (e.g., paragraphs or sections).
- **FR-004**: The system MUST generate vector embeddings for each text chunk using the Cohere API.
- **FR-005**: The system MUST store the text chunks and their corresponding embeddings in a Qdrant vector store collection.
- **FR-006**: The system MUST associate metadata (a unique ID, the original URL, and the section/header it came from) with each stored text chunk.
- **FR-007**: The system MUST be designed to be idempotent and rerunnable, preventing data duplication by checking if content from a URL has already been ingested.
- **FR-008**: The system MUST handle errors gracefully, such as logging failures for invalid URLs or API unavailability, and continuing the process for other valid pages.

### Key Entities *(include if feature involves data)*

- **Content Chunk**: A piece of text extracted from a webpage. It is defined by a unique ID, the original URL it was sourced from, the section (e.g., heading) it belongs to, and the raw text content.
- **Embedding**: A vector representation of a Content Chunk, generated by the Cohere API. Each embedding is directly associated with one Content Chunk.

## Assumptions

- The GitHub Pages site has a logical structure with links between pages.
- The main content of each page is contained within standard HTML tags (e.g., `<p>`, `<h1>`, `<h2>`, etc.).
- The user has valid API keys for the Cohere API.
- The user has a running instance of Qdrant that is accessible to the ingestion pipeline.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of the URLs from the target GitHub Pages book are processed by the ingestion pipeline.
- **SC-002**: At least 95% of the main textual content from the book is successfully extracted, chunked, and stored in the Qdrant collection.
- **SC-003**: The average time to ingest and process a single page (text extraction, chunking, embedding, and storage) is less than 5 seconds.
- **SC-004**: The system can handle a full ingestion run of at least 1000 pages without crashing or running out of memory.
- **SC-005**: Embeddings are successfully generated and stored in Qdrant for 100% of the text chunks.
- **SC-006**: A semantic search in Qdrant for a specific topic mentioned in the book returns at least one relevant text chunk from the book in the top 5 results.
- **SC-007**: Running the ingestion pipeline multiple times on the same set of URLs results in no increase in the total number of entries in the Qdrant collection.
