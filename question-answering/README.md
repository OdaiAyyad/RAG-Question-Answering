# Question Answering with Embeddings

Ask about a unicorn startup and get an answer grounded in its record.

1. Each of 1,199 companies is turned into a short summary (location, industry, investors).
2. Every summary is embedded (about 63,000 tokens in total).
3. For each question, the closest summary is found with cosine similarity.
4. The model answers from that summary, and is told to answer only if it is certain.

## Data

The notebook reads `unicorns.csv`, a list of unicorn companies with data from CB Insights. It is not included here. Place it next to the notebook with these columns: `Company`, `Crunchbase Url`, `City`, `Country`, `Industry`, `Investors`.

**Limits:** only the single closest company is used, so questions that compare several companies will not work. The saved cell outputs come from the original run.
