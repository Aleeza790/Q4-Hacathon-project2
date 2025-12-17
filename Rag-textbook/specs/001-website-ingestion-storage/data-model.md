# Data Model

## Entities

### Content Chunk

A piece of text extracted from a webpage.

- **id**: `string` (UUID) - Unique identifier for the chunk.
- **url**: `string` - The original URL the content was sourced from.
- **section**: `string` - The section (e.g., heading) the content belongs to.
- **text**: `string` - The raw text content.

### Embedding

A vector representation of a Content Chunk.

- **id**: `string` (UUID) - The ID of the corresponding Content Chunk.
- **vector**: `float[]` - The vector embedding.
