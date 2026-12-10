# Question Answering with Embeddings

Ask about a unicorn startup and get an answer from its record.

1. Each of 1,199 companies is turned into a short summary (location, industry, investors).
2. Every summary is embedded locally with MiniLM.
3. For each question, the closest summary is found with cosine similarity.
4. If the question doesn't name that company, the answer is "I don't know" and the model is never called.
5. Otherwise the model answers using only that record.

| Test | Result |
|---|---|
| Search finds the right company (3,597 questions) | 99.7% or better |
| Answers about 30 random companies | 30/30 |
| Invented companies refused | 10/10 |

`python evaluate.py` repeats the last two.

## Data

The code reads `unicorns.csv`, a list of unicorn companies with data from CB Insights. It is not included here. Place it in this folder with these columns: `Company`, `Crunchbase Url`, `City`, `Country`, `Industry`, `Investors`.

**Limits:** one company per question, and the question has to name it. Questions that compare companies will not work.
