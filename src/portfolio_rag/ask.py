"""Ask the bot from the terminal: uv run python -m portfolio_rag.ask "Where did Eduardo study?" """

import re
import sys

from portfolio_rag.generation import answer
from portfolio_rag.tracing import langfuse


def main() -> None:
    question = " ".join(sys.argv[1:]).strip()
    if not question:
        sys.exit('usage: python -m portfolio_rag.ask "your question"')
    try:
        result = answer(question)
    except ValueError as e:  # rejected by the input guard
        sys.exit(str(e))
    print(result["text"], "\n")
    cited = {int(n) for n in re.findall(r"\[(\d+)\]", result["text"])}
    for s in result["sources"]:
        mark = "*" if s["n"] in cited else " "
        print(f"{mark}[{s['n']}] {s['heading_path']}  ({s['url']})")
        for img in s["images"]:
            print(f"      image: {img['src']}")
    print("\n* = cited in the answer")
    langfuse.flush()  # short-lived process: send the trace before exiting


if __name__ == "__main__":
    main()
