# RAG: retrieval augmented generation

A model only knows what was in its training data and what is in the prompt. RAG fills the prompt with relevant text from your own documents at question time, so the answer is grounded in them and can cite its sources.

## The two phases

**Ingestion (offline, run when documents change)**
1. Load the documents (markdown, PDF, web pages).
2. Split them into chunks of a few hundred tokens, with a small overlap so sentences are not cut from their context.
3. Compute an **embedding** for each chunk: a vector of numbers where texts with a similar meaning end up close together.
4. Store vectors, text and metadata (file name, title) in a **vector store**.

**Query (online, for each question)**
1. Embed the question with the same embedding model.
2. Retrieve the top-k closest chunks (k is often 3 to 5) by cosine similarity.
3. Put those chunks in the prompt and ask the model to answer only from them.
4. Return the answer with the sources taken from the chunk metadata.

## Things that go wrong

- Chunks too big (diluted meaning) or too small (no context).
- Different embedding models at ingestion and at query time.
- The model ignores the context. Say explicitly: "if the context does not contain the answer, say so".
- Stale documents: re-ingest after every change.

## RAG versus fine-tuning

RAG is cheaper to update (change the document, re-ingest) and gives traceable sources. Fine-tuning changes the model's behaviour or style but is a poor way to add facts.
