# Gemini Multimodal Embeddings Research

Date: 2026-04-06

## Bottom line

Yes. This repo can use Gemini for multimodal embedding search.

The best fit is `gemini-embedding-2-preview`, which Google documents as a unified embedding model for text, images, video, audio, and PDFs. Your repo already has `GEMINI_API_KEY` in `.env`, and a live probe from this workspace succeeded for both:

- text embedding requests
- image embedding requests against a real repo PNG

## What the repo does today

Current retrieval is OpenAI-specific:

- `MyWork/knowledge/src/thermo_knowledge/openai_store.py` uploads prepared files into an OpenAI vector store and searches that store
- `MyWork/knowledge/src/thermo_knowledge/config.py` only loads `OPENAI_API_KEY` and `OPENAI_VECTOR_STORE_ID`
- `MyWork/knowledge/src/thermo_knowledge/powerpoint.py` uses OpenAI vision summarization to turn slide images into text before upload

So the current system is not just "using OpenAI embeddings." It is using OpenAI as both:

- the embedding provider
- the managed vector store and search backend

## What Gemini changes

Gemini can replace the embedding model cleanly, but not the current OpenAI vector-store API calls.

That means a Gemini migration is really:

1. Replace embedding generation.
2. Replace the vector storage/search layer.

## Recommended architecture

For this repo, the simplest practical design is:

- Gemini for embeddings: `gemini-embedding-2-preview`
- Local vector index: FAISS or Chroma
- Keep the current corpus preparation pipeline as the ingestion front door

Why this is the best fit:

- you already have prepared markdown/text extraction for `.md`, `.txt`, `.vtt`, `.docx`, `.pdf`, and `.pptx`
- you already render slide images for PowerPoints
- a local index keeps the repo self-contained and avoids coupling retrieval to one provider's managed vector-store product
- it lets you store separate vectors for text chunks and image assets in one shared embedding space

## Repo-specific migration plan

### Option A: Minimal migration

Keep most of the current pipeline, but:

- replace `openai_store.py` with a provider-agnostic embedding + local index module
- keep text extraction as-is
- keep slide image rendering as-is
- index both:
  - prepared text chunks
  - slide screenshots / image files

Search flow:

- embed the user query with Gemini
- run nearest-neighbor search locally
- return matching text chunks and matching image-backed records

This is the best first implementation.

### Option B: Full multimodal-first ingestion

In addition to text chunks, also embed:

- standalone screenshots in `Information/`
- rendered slide images from `.pptx`
- optionally PDFs page-by-page as image or document inputs

This should improve retrieval for visually dense materials such as diagrams, whiteboards, slides, and screenshots.

## Important implementation note

With Gemini multimodal embeddings, the PowerPoint visual-summary step becomes optional rather than required.

Today the repo uses OpenAI vision to create text summaries for slide images, then uploads the resulting markdown. With Gemini multimodal embeddings, you can instead embed the slide images directly and search them in the same vector space as text queries.

You may still want text summaries for:

- human-readable previews
- auditability
- keyword fallback

But they would no longer be the only way to make visuals searchable.

## Practical limitations

- `gemini-embedding-2-preview` is a preview model, so API behavior, quotas, and quality may change.
- The current repo has no local vector database dependency installed yet.
- The CLI and MCP server are written around OpenAI vector store semantics, so some refactor is required.
- Chunking logic will matter more once you move to your own index.

## Suggested implementation order

1. Add provider-neutral settings for Gemini and local index paths.
2. Add a Gemini embedding client.
3. Add a local vector backend.
4. Chunk prepared text documents before indexing.
5. Index slide images and screenshots alongside text chunks.
6. Update CLI search and MCP search to query the local index.
7. Keep OpenAI as an optional fallback during migration if desired.

## Live checks run from this repo

I ran small live checks using the existing `GEMINI_API_KEY` from `.env`:

- text embedding request: succeeded
- image embedding request on `Information/course_materials/2026-04-06_ws7-ws8-screenshots/2026-04-06_ws7-ws8-screenshot-01.png`: succeeded
- quick cosine check showed the image vector scored higher against a relevant workshop-style text query than against an unrelated muffin recipe query

This does not prove benchmark quality, but it does confirm the API key and multimodal embedding path work from this workspace.

## Cost snapshot from Google docs

Google's Gemini API pricing page currently lists:

- `gemini-embedding-2-preview` text input: $0.20 / 1M tokens
- image input: $0.45 / 1M tokens, listed as about $0.00012 per image
- audio input: $6.50 / 1M tokens
- video input: $12.00 / 1M tokens

## Recommended decision

Yes, migrate if your main pain point is visual retrieval across slides, screenshots, and other image-heavy course material.

I would not replace the repo with another provider-managed vector store first. I would move to:

- Gemini embeddings
- a local vector index
- a provider-neutral search pipeline

That gives you real multimodal retrieval without keeping the repo locked to OpenAI vector-store APIs.

## Sources

- Gemini embeddings docs: https://ai.google.dev/gemini-api/docs/embeddings
- Gemini pricing docs: https://ai.google.dev/gemini-api/docs/pricing
