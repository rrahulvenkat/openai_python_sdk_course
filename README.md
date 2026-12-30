# OpenAI Python SDK Course

A hands-on course in the OpenAI Python SDK, using both OpenAI models and open models
running locally on Ollama.

**Length:** 15 modules over 17 weeks, at a flexible pace.

**How labs work:** build each lab on Ollama first (free), then repeat it on OpenAI and
note what differs. Items marked † are OpenAI-only.

## Course map

Status: ⬜ not started, 🔄 in progress, ✅ done

### Stage 1: Foundations

| Week | Module | Main concepts | Build | Status |
|---|---|---|---|---|
| 1 | M01 LLM fundamentals | Tokens, context, sampling, inference; running a first Ollama model | [Notebook of model experiments](m01_llm_fundamentals/README.md) | 🔄 |
| 2 | M02 OpenAI SDK fundamentals | Client, keys, `base_url`, errors, retries, timeouts, token cost; pagination, raw responses, per-request options, custom HTTP client; reading the SDK's types and API reference | [One script that runs on both providers](m02_sdk_fundamentals/README.md) | 🔄 |
| 3 | M03 Responses, Chat Completions and conversations | Both APIs, message roles, manual history, stored state† | [Command-line chat assistant](m03_conversations/README.md) | 🔄 |

### Stage 2: Core SDK skills

| Week | Module | Main concepts | Build | Status |
|---|---|---|---|---|
| 4 | M04 Prompt and context engineering | Instructions, examples, trimming history, reasoning effort, prompt caching, token counting†, a first small test set | [Content generator with 10 test cases](m04_prompt_engineering/README.md) | 🔄 |
| 5 | M05 Structured outputs | JSON Schema, Pydantic, validation, retrying bad output | [Invoice data extractor](m05_structured_outputs/README.md) | 🔄 |
| 6 | M06 Function calling and tools | Tool schemas, the tool loop, tool errors, safe execution; built-in web search, file search and code interpreter† | Tool-using assistant | ⬜ |
| 7 | M07 Streaming and async | Stream events, `AsyncOpenAI`, concurrency limits | Streaming chatbot | ⬜ |
| 8 | M08 Multimodal and files | Image input, audio, image generation†, Files API and large uploads† | Image and voice assistant | ⬜ |

### Stage 3: Local models

| Week | Module | Main concepts | Build | Status |
|---|---|---|---|---|
| 9 | M09 Ollama in depth | Quantisation, memory, Modelfile, context size, native `ollama` package, REST API | Custom local model and assistant | ⬜ |
| 10 | M10 Provider-independent design | Adapters, configuration, capability differences, fallback, choosing a model; vLLM and LM Studio overview | Reusable provider layer and model comparison | ⬜ |

### Stage 4: Applications and agents

| Week | Module | Main concepts | Build | Status |
|---|---|---|---|---|
| 11–12 | M11 Embeddings and RAG | Embeddings, chunking, local vector database, hosted vector stores†, retrieval quality, citations | Document Q&A app | ⬜ |
| 13 | M12 MCP and the Agents SDK | MCP servers, Runner, handoffs, guardrails, tracing | Research agent | ⬜ |

### Stage 5: Quality and production

| Week | Module | Main concepts | Build | Status |
|---|---|---|---|---|
| 14 | M13 Evaluation, testing and security | Eval sets, mocked tests, LLM judges, latency and cost, prompt injection, moderation† | Evaluation suite for the RAG app | ⬜ |
| 15 | M14 Advanced OpenAI platform features† | Batch jobs, background responses, webhooks, Realtime voice over WebSockets | Background job with a webhook, and a small voice demo | ⬜ |
| 16–17 | M15 Production and capstone | FastAPI, Docker, logging, rate limits, secrets, deployment | Deployed app combining earlier modules | ⬜ |

## Where Ollama differs from OpenAI

From [Ollama's compatibility docs](https://docs.ollama.com/api/openai-compatibility),
checked on 27 December 2026:

- **Conversation state (M03):** no `previous_response_id` or `conversation`. Send the
  history yourself.
- **Structured outputs (M05):** schemas worked in our tests of the Responses API, but
  Ollama's docs don't list them there. `:cloud` models don't support them.
- **Tools (M06):** `tool_choice` is not supported, so you can't force a tool call.
- **Images (M08):** base64 only, no image URLs.
- **Context size (M09):** can't be set through the OpenAI SDK. Set it in a Modelfile.

## Not covered

- **Shut down by OpenAI:** Assistants API (August 2026), hosted Evals (November 2026)
  and self-serve fine-tuning (December 2026). Skip tutorials that use them. See
  [OpenAI's deprecations page](https://developers.openai.com/api/docs/deprecations).
- **Not needed for this course:** admin and organisation endpoints, Azure and Bedrock
  setup.

## Working rules

- Keep API keys and model names in `.env`, not in code. `.env` is git-ignored.
- Set a monthly spending limit on the OpenAI account before M02.
- Models with a `:cloud` tag run on Ollama's servers, not on your machine.
- Before each module, check its OpenAI features against the current docs.
