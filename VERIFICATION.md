# Verification

Date: 2026-12-10. Windows 11, Python 3.11, langchain 0.3.27, langchain-community 0.3.27, langchain-openai 0.3.29, faiss-cpu 1.11.0.post1, openai 1.109.1.

Both notebooks' code was run with a **stand-in model** in place of OpenAI. This checks the program logic, not the quality of the answers.

| Bug | Cause | Fix | Check |
|---|---|---|---|
| Exam generator gave up with "Agent stopped due to iteration limit" (seen in the original run) | The agent kept calling the tool again instead of returning its questions | `return_direct=True` on the tool | With a stand-in model that always asks for the tool: before, 30 model calls and no questions; after, 2 calls and the questions are returned |
| Question about Pentera could not be answered (seen in the original run) | The context from an earlier question (Minio) was reused | One `answer(question)` function that searches again for every question | Questions about Pentera and Minio each received their own company's record, using the real data file |

Not tested: a run against the real OpenAI API after these changes.
