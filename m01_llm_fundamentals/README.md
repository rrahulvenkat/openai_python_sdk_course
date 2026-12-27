# M01: LLM fundamentals

**Goal:** understand what a language model does when you call it, so the SDK's settings
make sense in M02.

**You need:** Ollama running with `llama3.2`. No OpenAI key, no cost.

**How to work:** read these notes, then run [experiments.ipynb](experiments.ipynb) from
top to bottom. Guess each result before you run the cell.

## 1. A model predicts the next token

A large language model (LLM) takes some text and gives a probability to every possible
next piece of text. One piece is picked, added to the end, and the process repeats:

```
"The capital of France is"  →  " Paris"  →  "."  →  (stop)
```

Running a trained model like this is called **inference**. Learning the probabilities in
the first place is **training**. In this course you only do inference.

The model is not looking facts up. It produces likely text, which is why it can be
fluent and wrong at the same time. A confident false answer is called a
**hallucination**.

## 2. Tokens

Models read **tokens**, not words. A token may be a word, part of a word or punctuation:

```
Tokenization is unbelievable!  →  Token | ization |  is |  unbelievable | !
```

- In English, a token is about four characters on average.
- Each model family has its own tokenizer, so counts differ between models.
- Tokens matter because API prices, speed and size limits are all measured in them.

## 3. Context window

The **context window** is the most tokens a model can handle in one call. Your input and
the model's output share it.

Two limits are easy to confuse:

- **What the model supports:** 131,072 tokens for `llama3.2`.
- **What Ollama has loaded it with:** often much less, to save memory. The `CONTEXT`
  column of `ollama ps` shows it.

If a chat outgrows the loaded size, Ollama can drop the oldest messages without an
error. The model then "forgets" them.

## 4. Sampling

**Sampling** is how the next token is picked from the probabilities.

| Setting | What it does |
|---|---|
| `temperature` | 0 picks the likeliest token. Higher values give unlikely tokens more chance. |
| `top_p` | Keeps only the likeliest tokens whose probabilities add up to this value. |
| `seed` | Makes the random choices repeatable on the same setup. |

Use a low temperature for extraction and classification, and a higher one for
brainstorming. Temperature 0 makes output steadier, not more truthful.

## 5. Chat is formatted text

Chat models are trained on conversations with three main roles:

- **system:** how the model should behave
- **user:** what you say
- **assistant:** what the model said

A **chat template** turns those messages into one long text with special marker tokens.
The model then predicts what comes next, as always.

The model also has **no memory between calls**. A chat app seems to remember because it
sends the whole conversation again every time. You will build this in M03.

## 6. What is inside a local model

`ollama show llama3.2` describes the model on your machine:

- **Parameters (3.2B):** the 3.2 billion learned numbers, also called **weights**. More
  parameters usually means more capable, slower and larger.
- **Quantization (Q4_K_M):** the weights are stored at roughly 4 bits each instead of
  16. This saves a lot of memory for a small loss in quality. M09 covers it in depth.

Most current LLMs use the **transformer** design. Its key idea is **attention**: when
predicting a token, the model weighs up which earlier tokens matter most.

## Check yourself

Answer first, then open each one.

<details><summary>1. Why might the same prompt give two different answers?</summary>

The next token is sampled at random from the probabilities, unless the temperature is 0
or the seed is fixed.
</details>

<details><summary>2. You tell a model your name. Your next API call asks for it, and it doesn't know. Why?</summary>

Calls are independent. The second call must include the earlier messages.
</details>

<details><summary>3. Does temperature 0 stop hallucinations?</summary>

No. It picks the likeliest token, and the likeliest text can still be false.
</details>

<details><summary>4. A long chat ignores an instruction from the start. What would you check first?</summary>

Whether the conversation has outgrown the loaded context size, so that the instruction
was dropped.
</details>

## Done when

- [ ] Every notebook cell has run
- [ ] You have done the three exercises at the end
- [ ] You can answer the four questions above without looking

Then mark M01 as ✅ in the [course map](../README.md).
