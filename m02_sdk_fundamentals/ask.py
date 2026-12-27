"""Ask one question on Ollama, OpenAI or both, using the same SDK code.

    python ask.py "Why is the sky blue?"
    python ask.py "Why is the sky blue?" --provider both
"""

import argparse
import os
import sys
import time

import openai
from dotenv import load_dotenv
from openai import OpenAI

# US dollars per million tokens: (input, cached input, output).
# Checked 27 December 2026: https://developers.openai.com/api/docs/pricing
PRICES = {"gpt-6-luna": (0.10, 0.01, 0.50)}


def connect(provider):
    """Return (client, model name) for a provider. This is the only part that differs."""
    if provider == "ollama":
        client = OpenAI(
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
            api_key="ollama",  # the SDK needs a value, but Ollama ignores it
            timeout=120,
        )
        return client, os.getenv("OLLAMA_MODEL", "llama3.2")

    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise ValueError("OPENAI_API_KEY is not set. Add it to your .env file.")
    return OpenAI(api_key=key, timeout=60), os.getenv("OPENAI_MODEL", "gpt-6-luna")


def describe_cost(provider, model, usage):
    if provider == "ollama":
        return "free (local)"
    if model not in PRICES:
        return "unknown (add the model to PRICES)"
    input_price, cached_price, output_price = PRICES[model]
    cached = usage.input_tokens_details.cached_tokens
    dollars = (
        (usage.input_tokens - cached) * input_price
        + cached * cached_price
        + usage.output_tokens * output_price
    ) / 1_000_000
    return f"${dollars:.6f}"


def ask(provider, question):
    """Ask the question and print the answer. Return True if it worked."""
    print(f"\n=== {provider} ===")
    try:
        client, model = connect(provider)
        start = time.perf_counter()
        response = client.responses.create(
            model=model,
            instructions="Answer clearly in at most three sentences.",
            input=question,
        )
        seconds = time.perf_counter() - start
    # Order matters: the specific errors must come before the general ones.
    except ValueError as error:
        print(f"Setup problem: {error}")
    except openai.AuthenticationError:
        print("The API key was rejected. Check OPENAI_API_KEY.")
    except openai.NotFoundError:
        print(f"Model {model!r} was not found. Check the name in .env.")
    except openai.RateLimitError as error:
        print(f"Rate or spending limit reached: {error}")
    except openai.APITimeoutError:
        print("The request timed out.")
    except openai.APIConnectionError:
        print("Could not connect. For Ollama, check that the app is running.")
    except openai.APIStatusError as error:
        print(f"The API returned an error {error.status_code}: {error}")
    else:
        usage = response.usage
        print(response.output_text)
        print(f"\nModel:  {model}")
        print(f"Tokens: {usage.input_tokens} in, {usage.output_tokens} out")
        print(f"Time:   {seconds:.1f} s")
        print(f"Cost:   {describe_cost(provider, model, usage)}")
        return True
    return False


def main():
    parser = argparse.ArgumentParser(description="Ask a question on Ollama, OpenAI or both.")
    parser.add_argument("question")
    parser.add_argument("--provider", choices=["ollama", "openai", "both"], default="ollama")
    args = parser.parse_args()

    load_dotenv()
    providers = ["ollama", "openai"] if args.provider == "both" else [args.provider]
    results = [ask(provider, args.question) for provider in providers]
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
