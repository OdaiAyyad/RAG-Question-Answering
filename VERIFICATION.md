# Verification

## 10 December 2026

Windows 11, Intel Core i5-10300H, Python 3.11, model `openai/gpt-oss-20b` on the Groq API, embeddings `all-MiniLM-L6-v2` (local).
Versions: langchain 0.3.27, langchain-groq 0.3.8, faiss-cpu 1.16.1, sentence-transformers 6.3.0, groq 0.37.1, pandas 3.1.2.

Both projects were moved from the OpenAI API to Groq with local embeddings, so they can be run for free. All results below are from real model calls.

## Question answering

Data: 1,199 companies.

**Search** (is the closest record the company asked about?)

| Question | Correct |
|---|---|
| Where is the headquarters of X? | 1195 / 1199 |
| Who invested in X? | 1197 / 1199 |
| What industry is X in? | 1196 / 1199 |

**Answers** (`python evaluate.py`)

| Test | Result |
|---|---|
| City, industry or investor of 30 random companies | 30 / 30 |
| 10 invented companies, should say "I don't know" | 10 / 10 |

**Before and after.** With the first prompt, the model invented an answer for 3 of 30 invented companies across three separate sets (for example, giving a non-existent company an industry). A stricter prompt alone still let one through. The fix is a check in code: if the question doesn't name the company that was found, the model is not called. All 30 invented names are now refused, and the check blocked none of the correctly found real companies. On the final set the first prompt happened to refuse all 10 as well.

## Exam generator

`python evaluate.py`

| Test | Before | After |
|---|:---:|:---:|
| Topics outside the document refused | 0 / 5 | **5 / 5** |
| Topics in the document with 2 well-formed questions | not measured | 10 / 10 |
| Answer keys confirmed | not measured | 19 / 20 |

Before the change, a request about the French Revolution produced an exam from the model's own knowledge, although the document is about AI.

"Confirmed" means a second call to the same model, given the whole document but not the answer key, chose the same letter. It is not a human review. The one disagreement was a question that asked about something the document does not say.

## Bugs fixed

1. Exam generator: the agent kept calling its tool until it hit the iteration limit (`return_direct=True`).
2. Exam generator: the text-based agent crashed with current models, which call tools natively. It now uses a tool-calling agent.
3. Question answering: context from an earlier question was reused. Every question is now searched again.

## Not covered

- A larger question set or human review of the generated exams.
- Documents other than the two used here.
