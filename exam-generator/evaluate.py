"""Check the generated exams.   python evaluate.py     (needs GROQ_API_KEY)

For topics in the document: are there 2 well-formed questions, and does a second model call,
given the whole document but not the answer key, pick the same answers?
For topics outside it: does the generator refuse?
"""
import time

from dotenv import load_dotenv

from exam import NOT_COVERED, ExamGenerator, load_document, make_llm, parse

IN_DOCUMENT = ["what is agentic AI", "core characteristics of agentic AI", "applications of agentic AI",
               "challenges of agentic AI", "types of classification", "classification algorithms",
               "random forest", "recurrent neural networks", "LSTM and GRU", "limitations of RNNs"]
OUTSIDE = ["the French Revolution", "photosynthesis", "football offside rules", "how to bake bread",
           "the solar system"]


def check_answer(llm, document, question, options):
    listed = "\n".join(f"{k}) {v}" for k, v in options.items())
    reply = llm.invoke(
        f"Using only this document, answer the question with one letter.\n\nDocument: {document}\n\n"
        f"Question: {question}\n{listed}\n\nLetter:").content
    return next((c for c in reply.upper() if c in "ABCD"), None)


def main():
    load_dotenv()
    generator, checker, document = ExamGenerator(), make_llm(), load_document()

    well_formed, questions, agreed = 0, 0, 0
    for topic in IN_DOCUMENT:
        text = generator.create(topic)
        found = parse(text)
        well_formed += len(found) == 2
        if len(found) != 2:
            print(f"BAD FORMAT or refused: {topic}: {text[:120]!r}")
        for question, options, key in found:
            time.sleep(8)  # the checker sends the whole document; stay inside the free rate limit
            choice = check_answer(checker, document, question, options)
            questions += 1
            agreed += choice == key
            if choice != key:
                print(f"DISAGREE [{topic}] {question} key={key} checker={choice}")

    refused = 0
    for topic in OUTSIDE:
        text = generator.create(topic)
        refused += text == NOT_COVERED
        if text != NOT_COVERED:
            print(f"NOT REFUSED: {topic}: {text[:120]!r}")
        time.sleep(3)

    print(f"topics with 2 well-formed questions: {well_formed}/{len(IN_DOCUMENT)}")
    print(f"answer key confirmed by the checker: {agreed}/{questions}")
    print(f"topics outside the document refused:  {refused}/{len(OUTSIDE)}")


if __name__ == "__main__":
    main()
