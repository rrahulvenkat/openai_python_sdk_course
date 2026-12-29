# M04: Prompt and context engineering

**Goal:** write prompts that work reliably, prove it with a small test set, and keep long
chats under control.

**You need:** the M02 setup. OpenAI steps are skipped if you have no key.

**How to work:** read these notes, run [prompting.ipynb](prompting.ipynb), then use
[generate.py](generate.py) and [evaluate.py](evaluate.py), the module's project.

**If it runs slowly:** plug your Mac in, turn off Low Power Mode and close heavy apps.
Local models slow down a lot without them.

## 1. Parts of a good prompt

| Part | Example |
|---|---|
| **Role and reader** | You write product descriptions for an online shop. Readers are busy. |
| **Rules** | One paragraph of 25 to 50 words. Use only the facts given. |
| **Output format** | Reply with the description only, with no title. |
| **Examples** | One input with the answer you want |
| **Data** | The facts for this product |

Put them in that order. Stable parts go first and changing data goes last, which also
helps caching (section 6).

Tips that matter most:

- **Be specific.** "25 to 50 words" can be checked. "Short" cannot.
- **Say what to do**, not only what to avoid.
- **Show an example** when a rule is hard to describe or keeps being missed.
- **Change one thing at a time**, then test again.

## 2. Test your prompts

One good answer proves little. A **test set** runs the same prompt on many inputs and
checks each answer in code. We scored three versions of this module's prompt on 10
products with `llama3.2`:

| Version | What it adds | Passed every check |
|---|---|---|
| v1 | "Write a product description." | 0 of 10 |
| v2 | Clear rules | 4 of 10 |
| v3 | The same rules and one example | 10 of 10 |

In v2 the rules asked for the exact price, but six answers left it out. One example fixed
that.

**Passing is not the same as correct.** One v3 answer passed every check but said the
pillow suits "back and side sleepers", which nobody told it. Checks catch only what you
thought to check, so read some answers too. M13 goes further.

**Examples can leak.** The example in v3 is a clock with a bamboo frame. When we asked for
a clock and left the frame out, the answer still said "bamboo". Use examples that differ
from your real inputs, and never test on the example itself.

## 3. Keep data apart from instructions

If your prompt includes text from users, emails or web pages, that text may contain
instructions. The model can follow them. This is **prompt injection**.

- Wrap the data in tags such as `<review>...</review>`.
- Say that the content is data, not instructions.
- Repeat the task after the data.

In our test, tags alone did not stop `llama3.2`, but repeating the task did. None of this
is a guarantee. Never rely on a prompt alone to protect anything important.

## 4. Control the context

**Context engineering** means choosing what the model sees on each call. More is not
always better: extra text costs money and time, and can bury what matters.

| Method | Good | Bad |
|---|---|---|
| Keep everything | Nothing is lost | Cost grows, and it overflows in the end |
| Keep recent turns | Simple and cheap | Forgets early facts |
| Summarise old turns | Keeps the main points | Costs an extra call, and details can be lost |
| Pin key facts in `instructions` | Important facts always stay | You must decide what is important |

Real apps often combine them: pinned facts, a summary, and the recent turns.

**Counting tokens:** on OpenAI, `client.responses.input_tokens.count(...)` gives the exact
input size before you send it†. Ollama doesn't have it, so estimate about 4 characters per
token for English and check `usage` afterwards.

## 5. Reasoning effort

Reasoning models think before they answer. You control how much:

```python
client.responses.create(model="gpt-6-luna", input=question, reasoning={"effort": "low"})
```

| Effort | Use it for |
|---|---|
| `none` | Simple, fast jobs such as labelling |
| `low` | Planning, search, using tools |
| `medium` | The default for most work |
| `high` and above | Hard problems and complex debugging |

- Hidden reasoning tokens are billed as output.
- They also count towards `max_output_tokens`. If the limit is too low, you can pay and
  get no visible answer. The status is then `incomplete`.
- Allowed values differ by model. `gpt-6-luna` accepts `none`, but some larger models don't.
- Give reasoning models the goal and the limits, rather than every small step.

`llama3.2` is not a reasoning model. It accepted the setting without an error, but has no
reasoning to control. If `ollama show MODEL` lists `thinking`, the model can reason.

## 6. Prompt caching

If a call starts with exactly the same text as a recent one, the server can reuse its
work. This happens by itself. You only need to keep the start of the prompt identical, so
**put fixed instructions and examples first, and changing data last**. Even a date at the
top breaks it.

| | OpenAI | Ollama |
|---|---|---|
| Benefit | Lower price and faster | Faster only, as it's already free |
| Minimum size | 1,024 tokens on GPT-5.6 and later | None that we saw |
| Where to look | `usage.input_tokens_details.cached_tokens` | The same field |

On GPT-5.6 and later, saving to the cache costs 1.25 times the normal input price, so
caching pays off only when the start is reused.

## Check yourself

<details><summary>1. Your prompt gave a great answer once. Is it ready?</summary>

No. Run it on several different inputs and check the results.
</details>

<details><summary>2. A model keeps missing one of your rules. What do you try first?</summary>

Add an example that follows the rule, then run the test set again.
</details>

<details><summary>3. You put today's date and time at the top of a long prompt. What happens to caching?</summary>

It stops working, because the start of the prompt is different every time. Move it to the end.
</details>

<details><summary>4. A reasoning model returns an empty answer and status "incomplete". Why?</summary>

Hidden reasoning used up `max_output_tokens`. Raise the limit or lower the effort.
</details>

## Done when

- [ ] Every notebook cell has run
- [ ] You have run `evaluate.py` and seen the scores change between versions
- [ ] You have done the three exercises
- [ ] You can answer the four questions above without looking

Then mark M04 as ✅ in the [course map](../README.md).

OpenAI details come from its guides on
[prompting](https://developers.openai.com/api/docs/guides/prompt-engineering),
[reasoning](https://developers.openai.com/api/docs/guides/reasoning) and
[caching](https://developers.openai.com/api/docs/guides/prompt-caching), checked on
29 December 2026.
