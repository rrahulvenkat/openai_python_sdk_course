# M02: OpenAI SDK fundamentals

**Goal:** call a model with the OpenAI Python SDK, handle what can go wrong, and run the
same code on Ollama and OpenAI.

**You need:** Ollama running with `llama3.2`. An OpenAI key is optional: without one, the
OpenAI steps are skipped.

**How to work:** do the setup, read these notes, then run
[sdk_basics.ipynb](sdk_basics.ipynb). Finish by reading and running [ask.py](ask.py),
the module's project.

## Setup

From the project's root folder:

```bash
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

To use OpenAI as well:

1. Create a key on the [API keys page](https://platform.openai.com/settings/organization/api-keys).
2. In [settings](https://platform.openai.com/settings/), open **Limits**, set a monthly
   spend limit and turn on **Enforce a hard limit**. An alert alone doesn't stop
   spending. Enforcement is not instant, so spending can go slightly over.
3. Paste the key after `OPENAI_API_KEY=` in `.env`.

Never put a key in code, a notebook or a chat. If one leaks, delete it and make another.

## 1. One client, two providers

The **client** holds the connection settings: where to send requests, and which key to use.

```python
from openai import OpenAI

cloud = OpenAI()  # reads OPENAI_API_KEY from the environment
local = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
```

Everything after that is the same for both. The key is required by the SDK, but Ollama
ignores its value.

## 2. Making a call

```python
response = local.responses.create(
    model="llama3.2",
    instructions="Be brief.",     # how to behave
    input="What is an API?",      # what you ask
)
print(response.output_text)
```

This is the **Responses API**, OpenAI's main API. M03 compares it with the older Chat
Completions API.

| Part of the response | What it holds |
|---|---|
| `output_text` | All the text, joined together |
| `output` | The full list of items, which can also include tool calls and reasoning |
| `usage` | Token counts, used to work out cost |
| `status` | `completed`, or `incomplete` if it was cut off |

**Ollama differs:** in our test, a reply cut off by `max_output_tokens` still said
`completed`. Compare `usage.output_tokens` with your limit instead.

## 3. Errors

| Error | Usual cause | What to do |
|---|---|---|
| `AuthenticationError` (401) | Wrong or missing key | Fix the key |
| `BadRequestError` (400) | Invalid setting | Fix the request |
| `NotFoundError` (404) | Wrong model name | Check the name |
| `RateLimitError` (429) | Too many requests, or spending limit reached | Wait, or check your limits |
| `InternalServerError` (500+) | Problem on the server | Try again later |
| `APIConnectionError` | Can't reach the server | Check the network, or that Ollama is running |
| `APITimeoutError` | Took too long | Allow more time, or ask for less |

`APITimeoutError` is a kind of `APIConnectionError`, so catch it first. The numbered
errors are all kinds of `APIStatusError`.

## 4. Retries and timeouts

- The SDK **retries twice** by default on connection errors, timeouts and status 408,
  409, 429 and 500+. It waits a little longer each time.
- It does not retry errors such as 400 or 401, because repeating them won't help.
- The default **timeout is 10 minutes** for each attempt, so set a shorter one.

```python
client = OpenAI(timeout=30, max_retries=3)               # for every call
client.with_options(timeout=5).responses.create(...)     # for one call
```

## 5. Cost

Price is per million tokens, and output costs more than input. For `gpt-6-luna`, on
27 December 2026:

| Input | Cached input | Output |
|---|---|---|
| $0.10 | $0.01 | $0.50 |

So 1,000 input tokens and 500 output tokens cost $0.0001 + $0.00025 = **$0.00035**.

`gpt-6-luna` is a **reasoning model**: it can think before it answers. Reasoning tokens
count as output, so you pay for them even though you don't see them. Check
[current prices](https://developers.openai.com/api/docs/pricing) before relying on these.

## 6. Finding things out for yourself

- **Hover** over a method in VS Code, or Cmd+click it, to see its parameters and types.
- [API reference](https://developers.openai.com/api/reference): every endpoint and field.
- [SDK README](https://github.com/openai/openai-python): errors, retries, pagination.
- [Ollama compatibility](https://docs.ollama.com/api/openai-compatibility): what works locally.

## Check yourself

<details><summary>1. What must you change to move a call from OpenAI to Ollama?</summary>

The client's `base_url` and `api_key`, and the model name.
</details>

<details><summary>2. Your timeout is 60 seconds. Why might a call take about three minutes to fail?</summary>

Timeouts are retried twice by default. That makes three attempts of up to 60 seconds each.
</details>

<details><summary>3. Why doesn't the SDK retry a 401 error?</summary>

The key would still be wrong. Retrying only helps with temporary problems.
</details>

<details><summary>4. Your code catches APIConnectionError before APITimeoutError. What goes wrong?</summary>

The timeout code never runs, because a timeout is also a connection error.
</details>

## Done when

- [ ] Every notebook cell has run
- [ ] `ask.py` answers a question on Ollama, and on OpenAI if you have a key
- [ ] You have done the three exercises
- [ ] You can answer the four questions above without looking

Then mark M02 as ✅ in the [course map](../README.md).
