# Exam Generator based on RAG

Give a topic and get two multiple-choice questions, each with four options and the correct answer marked.

1. The document ([ExamGenerator.txt](ExamGenerator.txt), notes about AI) is split into 500-character chunks.
2. The chunks are embedded locally and stored in a FAISS index.
3. A LangChain agent calls the `exam_creator` tool, which retrieves the 3 closest chunks and writes the questions from them.
4. If those chunks don't cover the topic, it says so.

| Test | Result |
|---|---|
| Topics in the document that produced 2 well-formed questions | 10/10 |
| Answer keys confirmed by a second model call | 19/20 |
| Topics outside the document refused | 5/5 |

Open `exam_generator.ipynb`, or run `python evaluate.py` to repeat the tests.

**Limit:** a question can occasionally go slightly beyond what the document says.
