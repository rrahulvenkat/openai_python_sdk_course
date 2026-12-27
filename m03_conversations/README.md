# M03: Responses, Chat Completions and conversations

**Goal:** build conversations that remember, and know both of OpenAI's text APIs.

**You need:** the M02 setup. OpenAI steps are skipped if you have no key.

**How to work:** read these notes, run [conversations.ipynb](conversations.ipynb), then
read and run [chat.py](chat.py), the module's project.

## 1. Two APIs for the same job

| | Responses | Chat Completions |
|---|---|---|
| Call | `client.responses.create` | `client.chat.completions.create` |
| Your messages | `input` (text or a list) | `messages` (always a list) |
| Behaviour rules | `instructions` | a `system` message |
| Reply text | `response.output_text` | `completion.choices[0].message.content` |
| Token counts | `input_tokens`, `output_tokens` | `prompt_tokens`, `completion_tokens` |
| Length limit | `max_output_tokens` | `max_completion_tokens` |
| Cut-off signal | `status == "incomplete"` | `finish_reason == "length"` |
| Built-in tools, stored state | Yes, on OpenAI | No stored state; you keep the history |

**Which to use?**

- **Responses for new work.** OpenAI recommends it, and still supports Chat Completions.
- **Chat Completions when you must.** Many open-model servers, libraries and tutorials
  use it, so you need to be able to read and write it.

This course uses Responses unless there is a reason not to.

## 2. Roles

| Role | Meaning |
|---|---|
| `user` | What the person says |
| `assistant` | What the model said |
| `system` / `developer` | Rules from you, the app's author |

Newer OpenAI models use `developer` for the author's rules. Many open models only know
`system`: in our test, `llama3.2` ignored a `developer` message without any error. The
`instructions` setting works on both providers, so prefer it.

## 3. Three ways to remember

Calls have no memory, so something must supply the earlier messages.

| Way | Who keeps the history | Ollama |
|---|---|---|
| **Manual history:** send the whole list each time | You | Yes |
| **`previous_response_id`**†: point to the last response | OpenAI, for 30 days by default | **No: ignored without an error** |
| **Conversations API**†: a lasting conversation with its own ID | OpenAI, with no 30-day limit | No |

Manual history is the default in this course. It works everywhere, and you control what
is kept.

```python
history = [{"role": "user", "content": "My name is Asha."}]
response = client.responses.create(model=model, input=history)

history += response.output                                    # keep the reply
history.append({"role": "user", "content": "What is my name?"})
response = client.responses.create(model=model, input=history)
```

Add all of `response.output`, not just the text. Reasoning models also return reasoning
items, and OpenAI says to send every item back.

### If OpenAI keeps the history

- **You still pay for it.** All earlier input tokens in the chain are billed again on
  every turn.
- **`instructions` are not carried over.** Send them with every call.
- **Responses are stored by default.** Pass `store=False` to turn that off, especially
  for private data.

## 4. Long chats cost more

Every turn resends everything before it. If each turn adds 100 tokens, turn 10 sends
about 1,000. Over the whole chat you have sent about 5,500, not 1,000.

Long chats therefore get slower, cost more, and in the end overflow the context window
(M01, section 3). M04 covers how to trim them.

## Check yourself

<details><summary>1. A chat works on OpenAI with previous_response_id, but forgets everything on Ollama. Why?</summary>

Ollama ignores that setting without an error. Send the history yourself.
</details>

<details><summary>2. Does previous_response_id save you input tokens?</summary>

No. It saves you from sending the text yourself, but the earlier tokens are still billed.
</details>

<details><summary>3. You use previous_response_id and the assistant stops talking like a pirate on turn 2. Why?</summary>

`instructions` apply only to the call that includes them. Send them every time.
</details>

<details><summary>4. A tutorial uses completion.choices[0].message.content. Which API is that?</summary>

Chat Completions. In Responses, it would be `response.output_text`.
</details>

## Done when

- [ ] Every notebook cell has run
- [ ] You have chatted in `chat.py`, saved the chat, and loaded it again
- [ ] You have done the three exercises
- [ ] You can answer the four questions above without looking

Then mark M03 as ✅ in the [course map](../README.md).

Rules for stored state come from OpenAI's
[conversation state guide](https://developers.openai.com/api/docs/guides/conversation-state),
checked on 27 December 2026.
