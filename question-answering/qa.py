"""Answer questions about unicorn startups from the closest company record."""
import ast
import re
import unicodedata

import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer

MODEL = "openai/gpt-oss-20b"

PROMPT = """Answer the question using only the company record below, never your own knowledge.
If the record is about a different company, or does not contain the answer, reply exactly: I don't know.

Record: {context}

Question: {question}
"""


def plain(text):
    """Lower-case letters and digits only, so "Checkout.com" matches "checkout com"."""
    text = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def summary(row):
    investors = ", ".join(ast.literal_eval(row["Investors"]))
    city = f"{row['City']} in " if pd.notna(row["City"]) else ""
    return (f"{row['Company']} has headquarters in {city}{row['Country']} and is in the field of "
            f"{row['Industry']}. The investors in the company are {investors}. "
            f"More info at {row['Crunchbase Url']}")


class CompanyIndex:
    def __init__(self, csv_path="unicorns.csv"):
        self.companies = pd.read_csv(csv_path)
        self.summaries = self.companies.apply(summary, axis=1).tolist()
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        self.vectors = self._embed(self.summaries)

    def _embed(self, texts):
        return self.model.encode(texts, normalize_embeddings=True, show_progress_bar=False)

    def search(self, question):
        """Return (company name, summary) for the record closest to the question."""
        best = int(np.argmax(self.vectors @ self._embed([question])[0]))
        return self.companies["Company"][best], self.summaries[best]


def answer(question, index, client, prompt=PROMPT):
    """Search again for every question, then answer from that company's record."""
    name, record = index.search(question)
    # The search always returns something. If the question does not name that company, we have no record for it.
    if f" {plain(name)} " not in f" {plain(question)} ":
        return "I don't know."
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt.format(context=record, question=question)}],
        temperature=0,
        max_completion_tokens=1024,
        reasoning_effort="low",
    )
    return response.choices[0].message.content.strip()
