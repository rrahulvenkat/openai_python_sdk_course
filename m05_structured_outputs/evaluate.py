"""Compare extracted invoices with the right answers.

    python evaluate.py                    # all test cases, up to 3 attempts each
    python evaluate.py --max-attempts 1   # no retries
    python evaluate.py --show             # print wrong values too

A case whose expected answer is null holds an invoice that should be rejected.
"""

import argparse
import json
from pathlib import Path

from extract import ExtractionError, connect, extract

TEST_CASES = Path(__file__).parent / "test_cases.json"


def matches(field, got, expected):
    """Items match on quantity and price. "fern" instead of "ferns" is not a mistake."""
    if field == "items":
        def key(items):
            return [(item["quantity"], item["unit_price"]) for item in items]
        return key(got) == key(expected)
    return got == expected


def main():
    parser = argparse.ArgumentParser(description="Score the invoice extractor.")
    parser.add_argument("--max-attempts", type=int, default=3)
    parser.add_argument("--limit", type=int, help="use only the first N test cases")
    parser.add_argument("--show", action="store_true", help="print wrong values")
    parser.add_argument("--provider", choices=["ollama", "openai"], default="ollama")
    args = parser.parse_args()

    cases = json.loads(TEST_CASES.read_text(encoding="utf-8"))[: args.limit]
    client, model = connect(args.provider)
    print(f"Model: {model}, test cases: {len(cases)}, attempts allowed: {args.max_attempts}")

    counts = {"correct": 0, "rejected": 0, "WRONG": 0}
    for case in cases:
        expected = case["expected"]
        details = []
        try:
            invoice, attempts = extract(client, model, case["text"], args.max_attempts)
        except ExtractionError as error:
            result = "correct" if expected is None else "rejected"
            note = "rejected, as it should be" if expected is None else "a person must check it"
            details = [str(error)]
        else:
            data = invoice.model_dump(mode="json")
            if expected is None:
                result, note = "WRONG", "accepted a bad invoice"
                details = [json.dumps(data, ensure_ascii=False)]
            else:
                wrong = [field for field in expected if not matches(field, data[field], expected[field])]
                result = "WRONG" if wrong else "correct"
                note = f"attempts: {attempts}" + (f", wrong: {', '.join(wrong)}" if wrong else "")
                details = [f"{field}: got {data[field]!r}, expected {expected[field]!r}" for field in wrong]
        counts[result] += 1
        print(f"  {case['name']:<20} {result:<9} {note}")
        if args.show:
            for line in details:
                print("    " + line.replace("\n", "\n    "))

    print("  " + ", ".join(f"{name}: {count}" for name, count in counts.items()))


if __name__ == "__main__":
    main()
