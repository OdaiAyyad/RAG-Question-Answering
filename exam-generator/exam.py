"""Write multiple-choice questions about a topic, using only the text in a document."""
import re
from pathlib import Path

from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import StructuredTool
from langchain_groq import ChatGroq

DOCUMENT = Path(__file__).resolve().parent / "ExamGenerator.txt"
MODEL = "openai/gpt-oss-20b"
NOT_COVERED = "The document does not cover this topic."

PROMPT = """You are an exam writer. Use only the context below.

If the context does not explain the topic, reply exactly: NOT_COVERED

Otherwise write 2 multiple-choice questions in exactly this format, with no other text:

Q1. <question>
A) <option>
B) <option>
C) <option>
D) <option>
Answer: <A, B, C or D>

Q2. <question>
A) <option>
B) <option>
C) <option>
D) <option>
Answer: <A, B, C or D>

Context:
{context}

Topic: {topic}
"""


def load_document(path=DOCUMENT):
    text = Path(path).read_text(encoding="utf-8")
    text = re.sub(r"[^\x00-\x7F]+", " ", text)  # drop emoji and other symbols
    return re.sub(r"\s+", " ", text).strip()


def make_llm():
    return ChatGroq(model=MODEL, temperature=0, reasoning_effort="low", max_retries=8)


class ExamGenerator:
    def __init__(self, llm=None):
        splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
        embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
        self.store = FAISS.from_texts(splitter.split_text(load_document()), embeddings)
        self.llm = llm or make_llm()

    def create(self, topic):
        """Two questions from the 3 closest chunks, or a refusal if they do not cover the topic."""
        context = "\n".join(d.page_content for d in self.store.similarity_search(topic, k=3))
        reply = self.llm.invoke(PROMPT.format(context=context, topic=topic)).content.strip()
        return NOT_COVERED if "NOT_COVERED" in reply else reply

    def agent(self):
        """A LangChain agent that decides to call the generator as a tool."""
        def exam_creator(topic: str) -> str:
            return self.create(topic)

        tool = StructuredTool.from_function(
            exam_creator,
            description="Creates multiple-choice exam questions about a topic.",
            return_direct=True,  # hand the questions straight back instead of calling the tool again
        )
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You prepare exams. Use the exam_creator tool to write the questions."),
            ("human", "{input}"),
            ("placeholder", "{agent_scratchpad}"),
        ])
        return AgentExecutor(agent=create_tool_calling_agent(self.llm, [tool], prompt), tools=[tool],
                             max_iterations=3)


def parse(text):
    """Return [(question, {letter: option}, answer letter)] for every well-formed question."""
    pattern = re.compile(
        r"Q\d+[.)]\s*(.+?)\n\s*A\)\s*(.+?)\n\s*B\)\s*(.+?)\n\s*C\)\s*(.+?)\n\s*D\)\s*(.+?)\n\s*"
        r"Answer:\s*\**\s*([ABCD])\b", re.S)
    return [(m[0].strip(), dict(zip("ABCD", (o.strip() for o in m[1:5]))), m[5])
            for m in pattern.findall(text.replace("**", ""))]
