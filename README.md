# Shadows of Eldoria RAG Assistant

A Retrieval-Augmented Generation (RAG) assistant built with **Langflow**, **Google Gemini**, and **Chroma** to answer questions grounded in uploaded documents (*Shadows of Eldoria*).

## Architecture

The flow is divided into two pipelines inside Langflow:

1. **Ingestion Pipeline**
   - **Read File:** Loads uploaded source documents (`.pdf`, `.txt`, `.md`, `.docx`, etc.).
   - **Split Text:** Splits document text into chunks (`chunk_size=400`, `chunk_overlap=100`, separator `\n`).
   - **Knowledge (Ingest Mode):** Generates embeddings using **Google Generative AI** (`gemini-embedding-001` / `gemini-embedding-2`) and stores vectors in a local **Chroma** knowledge base (`sample`).

2. **Retrieval & Q&A Pipeline**
   - **Chat Input:** Accepts user queries from the Playground.
   - **Knowledge Base (Retrieve Mode):** Exposed as a tool (`retrieve_data`, `top_k=5`) for semantic similarity search over the Chroma store.
   - **Agent (`gemini-3.5-flash-lite`):** Decides when to query the Knowledge Base tool and synthesizes grounded answers.
   - **Chat Output:** Returns the final response to the user.

## Tech Stack
- **Orchestration:** Langflow
- **LLM:** Google Gemini (`gemini-3.5-flash-lite`)
- **Embeddings:** Google Generative AI Embeddings
- **Vector Store:** Chroma (Local)

## How to Run
1. Install and start Langflow:
   ```bash
   pip install langflow
   langflow run
   ```
2. Import `RAG.json` into your Langflow workspace.
3. Configure your **Google Generative AI API Key** in Langflow's global provider settings (or directly in the `Knowledge` and `Agent` nodes).
4. Create/select the knowledge base (`sample`) with a Google Gemini embedding model, upload your *Shadows of Eldoria* document in the **Read File** node, and run the ingestion branch once.
5. Open the **Playground** to ask questions.

## Sample Test Queries
- *"Summarize the key themes/events in Shadows of Eldoria."*
- *"Who are the main characters or factions mentioned in the document?"*
- *"Explain [specific topic/event from the document]."*

## Known Limitations
- Because retrieval uses semantic vector search (`top_k=5`), queries asking for global metadata (e.g., *"list all filenames in the knowledge base"*) only inspect the top 5 matching chunks rather than the entire vector index.
