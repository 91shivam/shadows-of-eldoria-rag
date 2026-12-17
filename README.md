# Shadows of Eldoria RAG Assistant

A Retrieval-Augmented Generation (RAG) assistant built with **Langflow**, **Google Gemini**, and **Chroma** to answer questions strictly grounded in uploaded documents (*Shadows of Eldoria* and reference PDFs).

## Architecture

The flow is divided into two pipelines inside Langflow:

1. **Ingestion Pipeline**
   - **Read File:** Loads uploaded source documents (`.pdf`, `.txt`, `.md`, `.docx`, etc.).
   - **Split Text:** Splits document text into chunks (`chunk_size=400`, `chunk_overlap=100`, separator `\n`).
   - **Knowledge (Ingest Mode):** Generates embeddings using **Google Generative AI** (`gemini-embedding-001`) and stores vectors in a local **Chroma** knowledge base (`sample`).

2. **Retrieval & Q&A Pipeline**
   - **Chat Input:** Accepts user queries from the Playground.
   - **Knowledge (Retrieve Mode):** Exposed as a toolset (`RETRIEVE_DATA`, `BUILD_KB_INFO`, `top_k=3`, `include_metadata=True`) for semantic similarity search over the Chroma store.
   - **Agent (`gemini-3.5-flash-lite`, `max_iterations=4`):** Queries the Knowledge Base toolset and synthesizes strictly document-grounded answers, refusing out-of-scope questions.
   - **Chat Output:** Streams the final response to the user.

## Tech Stack
- **Orchestration:** Langflow
- **LLM:** Google Gemini (`gemini-3.5-flash-lite`)
- **Embeddings:** Google Generative AI Embeddings (`gemini-embedding-001`)
- **Vector Store:** Chroma (Local)

## Screenshots

### Langflow Pipeline
![Langflow Canvas](screenshots/canvas/langflow_canvas.png)

### Q&A & Boundary Testing
See [`screenshots/qa/`](screenshots/qa/) for Playground test runs covering document summarization, detail extraction, story Q&A, and out-of-scope refusal.

## How to Run
1. Install and start Langflow:
   ```bash
   pip install langflow
   langflow run
   ```
2. Import `RAG.json` into your Langflow workspace.
3. Configure your **Google Generative AI API Key** in Langflow's global provider settings (or directly in the `Knowledge` and `Agent` nodes).
4. Create/select the knowledge base (`sample`) with a Google Gemini embedding model, upload your document(s) in the **Read File** node, and run the ingestion branch once.
5. Open the **Playground** to ask questions.

## Sample Test Queries
- *"Summarize the main topic and key points of the uploaded document in 4 bullet points."*
- *"What are the key names, dates, or rules mentioned in the document?"*
- *"Explain Shadows of Eldoria based only on the document."*
- *"Who won the Cricket World Cup in 2011?"* *(Out-of-scope test — verifies grounded refusal)*
- *"Tell me all the file names in the knowledge base."* *(Boundary test — verifies no hallucinated file lists)*

## Known Limitations
- **Agentic Tool-Calling Overhead:** Because the flow uses a tool-calling `Agent` (`RETRIEVE_DATA` / `BUILD_KB_INFO`), each query requires an initial LLM call to invoke retrieval, a vector search step (~2.1s–2.3s), and a second LLM call to synthesize the grounded response (~12s–16s total, ~2.2K–3.7K tokens).
- **Top-K Semantic Search vs. Full-Corpus Queries:** Retrieval returns the top `k=3` most semantically similar chunks, which works well for targeted Q&A and summaries, but is not suited for exhaustive corpus-wide queries (such as listing every filename in the knowledge base).
- **Local Knowledge Base Dependency:** The assistant is grounded strictly in documents ingested into the local Langflow knowledge base (`sample`) and requires Langflow + a valid Google Gemini API key to run locally.

## Future Improvements
- **Direct Retrieval Chain for Standard Q&A:** Add a direct `Query -> Vector Search -> LLM` path for simple questions to eliminate the extra tool-calling round trip and reduce latency and token usage.
- **Semantic Caching & Query Routing:** Introduce a lightweight query router and response cache (e.g., Redis) to handle repeated or clearly out-of-scope queries without running full vector retrieval.
- **Metadata Index for Document Listing:** Pair vector search with a lightweight metadata/SQL index so users can query exact document inventories and filter by source file.
