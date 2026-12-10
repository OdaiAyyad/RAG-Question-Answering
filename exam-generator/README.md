# Exam Generator based on RAG

Type a topic and get two multiple-choice questions, each with four options and the correct answer marked.

1. The document ([ExamGenerator.txt](ExamGenerator.txt), notes about AI) is split into 500-character chunks.
2. The chunks are embedded and stored in a FAISS index.
3. A LangChain agent calls the `exam_creator` tool, which retrieves the 3 closest chunks and writes the questions from them.

Open `exam_generator.ipynb`, run it, enter a topic, and type `exit` to stop.

**Limit:** if the topic is not in the document, the questions will still come from whatever text is closest, so they may be off topic.
