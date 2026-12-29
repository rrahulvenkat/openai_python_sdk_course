"""Write a product description from a few facts.

    python generate.py --name "Tidy Shelf" --price '$28' --facts "60 cm wide; solid pine"

Keep the single quotes around the price, or the terminal will change it.
"""

import argparse
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

PROMPTS_FOLDER = Path(__file__).parent / "prompts"


def connect(provider):
    """Return (client, model name), as in M02."""
    load_dotenv()
    if provider == "ollama":
        url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
        return OpenAI(base_url=url, api_key="ollama", timeout=120), os.getenv("OLLAMA_MODEL", "llama3.2")
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise SystemExit("OPENAI_API_KEY is not set. Add it to your .env file.")
    return OpenAI(api_key=key, timeout=60), os.getenv("OPENAI_MODEL", "gpt-6-luna")


def load_prompt(version):
    return (PROMPTS_FOLDER / f"{version}.txt").read_text(encoding="utf-8").strip()


def format_product(product):
    """Lay out the facts the same way every time, matching the example in v3.txt."""
    return f"Name: {product['name']}\nPrice: {product['price']}\nFacts: {'; '.join(product['facts'])}"


def generate(client, model, prompt, product):
    settings = {}
    if model.startswith("gpt-"):
        # Hidden reasoning also counts towards max_output_tokens, so turn it off for this simple task.
        settings["reasoning"] = {"effort": "none"}
    else:
        settings["temperature"] = 0  # steadier results, so prompt versions are easier to compare
    response = client.responses.create(
        model=model,
        instructions=prompt,
        input=format_product(product),
        max_output_tokens=150,
        store=False,
        **settings,
    )
    return response.output_text.strip()


def main():
    parser = argparse.ArgumentParser(description="Write a product description.")
    parser.add_argument("--name", required=True)
    parser.add_argument("--price", required=True)
    parser.add_argument("--facts", required=True, help="facts separated by semicolons")
    parser.add_argument("--prompt", default="v3", help="prompt version in the prompts folder")
    parser.add_argument("--provider", choices=["ollama", "openai"], default="ollama")
    args = parser.parse_args()

    facts = [fact.strip() for fact in args.facts.split(";") if fact.strip()]
    client, model = connect(args.provider)
    product = {"name": args.name, "price": args.price, "facts": facts}
    print(generate(client, model, load_prompt(args.prompt), product))


if __name__ == "__main__":
    main()
