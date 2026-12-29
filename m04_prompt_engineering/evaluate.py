"""Score prompt versions against the test cases.

    python evaluate.py                       # v1, v2 and v3 on all 10 cases
    python evaluate.py --prompts v3 --show   # one version, with each answer
    python evaluate.py --limit 3             # a quick check
"""

import argparse
import json
import re
from pathlib import Path

from generate import connect, format_product, generate, load_prompt

TEST_CASES = Path(__file__).parent / "test_cases.json"
HYPE_WORDS = {
    "amazing", "best", "effortless", "effortlessly", "elevate", "exceptional", "incredible",
    "perfect", "premium", "revolutionary", "stunning", "ultimate",
}


def numbers_in(text):
    return set(re.findall(r"\d+(?:\.\d+)?", text))


def check(product, text):
    """Return each check's name and whether the text passed it."""
    words = set(re.findall(r"[a-z]+", text.lower()))
    return {
        "length": 25 <= len(text.split()) <= 50,
        "name": product["name"].lower() in text.lower(),
        "price": product["price"] in text,
        "tone": "!" not in text and not words & HYPE_WORDS,
        "numbers": numbers_in(text) <= numbers_in(format_product(product)),  # none invented
    }


def main():
    parser = argparse.ArgumentParser(description="Score prompt versions.")
    parser.add_argument("--prompts", nargs="+", default=["v1", "v2", "v3"])
    parser.add_argument("--limit", type=int, help="use only the first N test cases")
    parser.add_argument("--show", action="store_true", help="print each answer")
    parser.add_argument("--provider", choices=["ollama", "openai"], default="ollama")
    args = parser.parse_args()

    products = json.loads(TEST_CASES.read_text(encoding="utf-8"))[: args.limit]
    client, model = connect(args.provider)
    print(f"Model: {model}, test cases: {len(products)}")

    for version in args.prompts:
        prompt = load_prompt(version)
        results = []
        print(f"\n{version}")
        for product in products:
            text = generate(client, model, prompt, product)
            result = check(product, text)
            results.append(result)
            failed = [name for name, passed in result.items() if not passed]
            print(f"  {product['name']:<22} {'pass' if not failed else 'FAIL: ' + ', '.join(failed)}")
            if args.show:
                print(f"    {text}\n")
        perfect = sum(all(result.values()) for result in results)
        by_check = ", ".join(f"{name} {sum(r[name] for r in results)}" for name in results[0])
        print(f"  Passed every check: {perfect}/{len(results)}   ({by_check})")


if __name__ == "__main__":
    main()
