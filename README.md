# RAG Question Answering and Exam Generator

Two small projects built on the same idea: **find the most relevant text first, then let a language model work only from it** (Retrieval-Augmented Generation). Both refuse when they don't have the information, instead of making it up.

| Project | You give it | It gives you | Measured |
|---|---|---|---|
| [Question answering](question-answering/) | A question about 1,199 startups | An answer from that company's record | 30/30 correct, 10/10 invented companies refused |
| [Exam generator](exam-generator/) | A topic | 2 multiple-choice questions written from a document | 19/20 answer keys confirmed, 5/5 off-document topics refused |

Details and limits: [VERIFICATION.md](VERIFICATION.md).

![Real output from both projects](docs/demo.png)

## How it works

```mermaid
flowchart LR
    DOC["Documents"] --> EMB["Local embeddings (MiniLM)"]
    Q["Question or topic"] --> SEARCH["Similarity search"]
    EMB --> SEARCH
    SEARCH --> CHECK{"Does it cover this?"}
    CHECK -- yes --> LLM["Language model (Groq)"]
    CHECK -- no --> NO["Says it doesn't know"]
    LLM --> OUT["Answer or exam questions"]
```

## Run it

You need Python 3.11 and a free [Groq API key](https://console.groq.com/keys). Embeddings run on your machine.

```bash
cd exam-generator        # or: cd question-answering
pip install -r requirements.txt
cp ../.env.example .env  # add your key
jupyter notebook         # or: python evaluate.py
```
