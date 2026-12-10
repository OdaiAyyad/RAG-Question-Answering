"""Score the answers against the data file.

python evaluate.py [path/to/unicorns.csv]     needs GROQ_API_KEY
"""
import ast
import os
import re
import sys
import time

from dotenv import load_dotenv
from groq import Groq

from qa import CompanyIndex, answer, plain

# Companies that do not exist: the right answer is "I don't know".
INVENTED = ["Lumenfable", "Granitewing Capital", "Mosslight Health", "Tidebarrow", "Copperquill Media",
            "Northvane Robotics", "Embercrate", "Willowforge Data", "Skylantern Travel", "Pebblemint"]
QUESTIONS = {"City": "In which city is {} headquartered?",
             "Industry": "What industry is {} in?",
             "Investors": "Who invested in {}?"}
UNKNOWN = re.compile(r"(don'?t|do not) (know|have)|not (certain|sure|aware|able|have|enough|provide|mention|include|"
                     r"contain|list|found)|no (information|data|record|mention|details)|cannot|can'?t|unable|"
                     r"doesn'?t|does not|unknown", re.I)


def correct(field, row, reply):
    reply = plain(reply)
    if field == "Investors":
        return any(plain(name) in reply for name in ast.literal_eval(row[field]))
    if field == "Industry":  # accept any distinctive word of the industry name
        words = [w for w in plain(row[field]).split() if len(w) > 3 and w not in ("services", "internet")]
        return any(w in reply for w in words) or plain(row[field]) in reply
    return plain(row[field]) in reply


def main():
    load_dotenv()
    client = Groq(api_key=os.environ["GROQ_API_KEY"], max_retries=8)
    index = CompanyIndex(*sys.argv[1:2])
    known = index.companies.dropna(subset=["City"]).drop_duplicates("Company", keep=False)
    sample = known.sample(30, random_state=99)

    right = 0
    for n, (_, row) in enumerate(sample.iterrows()):
        field = list(QUESTIONS)[n % 3]
        reply = answer(QUESTIONS[field].format(row["Company"]), index, client)
        ok = correct(field, row, reply)
        right += ok
        if not ok:
            print(f"MISS {row['Company']} {field}: expected {row[field]!r}\n     got: {reply[:160]!r}")
        time.sleep(2)
    print(f"real companies answered correctly: {right}/30")

    refused = 0
    for n, name in enumerate(INVENTED):
        reply = answer(QUESTIONS[list(QUESTIONS)[n % 3]].format(name), index, client)
        ok = bool(UNKNOWN.search(reply.replace("’", "'")))
        refused += ok
        if not ok:
            print(f"MADE UP {name}: {reply[:160]!r}")
        time.sleep(2)
    print(f"invented companies correctly refused: {refused}/10")


if __name__ == "__main__":
    main()
