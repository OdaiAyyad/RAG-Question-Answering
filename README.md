# RAG Question Answering

Two small projects built on the same idea: **find the most relevant text first, then let a language model work from it** (Retrieval-Augmented Generation).

| Project | You give it | It gives you | Built with |
|---|---|---|---|
| [Exam generator](exam-generator/) | A topic | Multiple-choice questions written from a document | LangChain agent, FAISS, OpenAI `gpt-4o-mini` |
| [Question answering](question-answering/) | A question about startups | An answer based on the closest company record | OpenAI embeddings, cosine similarity, `gpt-3.5-turbo` |

## How it works

```mermaid
flowchart LR
    DOC["Documents"] --> EMB["Embeddings"]
    Q["Question or topic"] --> SEARCH["Similarity search"]
    EMB --> SEARCH
    SEARCH --> CTX["Most relevant text"]
    CTX --> LLM["Language model"]
    LLM --> OUT["Answer or exam questions"]
```

## Run it

You need Python 3.11 and an OpenAI API key. Each folder has its own notebook and `requirements.txt`. The notebook asks for the key when it starts, or reads `OPENAI_API_KEY` from your environment.

```bash
cd exam-generator        # or: cd question-answering
pip install -r requirements.txt
jupyter notebook
```

## Testing

Two bugs were found and fixed when the projects were merged. Details are in [VERIFICATION.md](VERIFICATION.md).
