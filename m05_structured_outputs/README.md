# M05: Structured outputs

**Goal:** get answers as data your code can use, and stop bad data before it does harm.

**You need:** the M02 setup. OpenAI steps are skipped if you have no key.

**How to work:** read these notes, run [structured.ipynb](structured.ipynb), then use
[extract.py](extract.py) and [evaluate.py](evaluate.py), the module's project.

## 1. Three ways to ask for data

| Method | Valid JSON? | Your fields and types? |
|---|---|---|
| Ask for JSON in the prompt | Usually | Not guaranteed |
| JSON mode: `{"type": "json_object"}` | Yes | Not guaranteed |
| **Structured outputs**: a schema | Yes | Yes |

Use structured outputs whenever the model supports them. The "yes" answers assume the
model finished and did not refuse (section 5).

## 2. Describe the data with Pydantic

```python
class Ticket(BaseModel):
    name: str
    order_id: str | None
    category: Literal["damaged", "late", "refund", "question"]

response = client.responses.parse(model=MODEL, input=text, text_format=Ticket)
ticket = response.output_parsed      # a Ticket object
```

The SDK turns the class into **JSON Schema**, a standard way to describe JSON, and turns
the answer back into an object.

| You want | Write |
|---|---|
| One of a fixed list | `Literal["USD", "EUR"]` |
| A value that may be missing | `str \| None` |
| A list of objects | `items: list[LineItem]` |
| A limit | `Field(ge=1)`, or `Field(min_length=1)` for a list |

There are two ways to call it:

- **`parse` with `text_format`** is the shortest. If the answer doesn't fit your class, it
  raises a `ValidationError` and you don't get the response.
- **`create` with `text={"format": ...}`** takes the schema itself. You validate the text,
  and still have it if that fails. The project uses this, because retries need it.

## 3. OpenAI's schema rules

- The top level must be an object, not a list or a choice between types.
- Every field must be `required`. For an optional value, allow `null`.
- Objects need `additionalProperties: false`. `parse` adds it for you. With `create`, put
  `model_config = ConfigDict(extra="forbid")` in each class and give fields no defaults.
- Some keywords, such as `allOf` and `not`, are not supported.
- The first call with a new schema is slower, while OpenAI processes it.

## 4. The right shape can hold wrong values

A schema controls the shape, not the truth. With `llama3.2` we saw:

- "40 lamps" become `4`, because our schema allowed 5 at most
- a missing quantity become `1`, because the field couldn't be null
- the word `"null"` in place of a real null
- the year 2027 become 3027

So check the values in your own code. The project makes two kinds of check:

| Check | Example |
|---|---|
| **Do the values agree?** | The items add up to the total |
| **Are they in the source?** | The total and the due year appear in the invoice text |

## 5. When there is no usable answer

| Problem | How you notice | What to do |
|---|---|---|
| Cut off | `status` is `incomplete` | Raise `max_output_tokens` |
| Refused | A `refusal` in the output | Don't retry. Show it or log it |
| Fails your checks | `ValidationError` | Retry with the error, then ask a person |

In our test, Ollama said `completed` even when the answer was cut off. Validate every time,
whatever the status says.

## 6. Retrying, and its danger

To retry, send the model its answer, the error message and a request to correct it. Set a
limit on attempts. If the last one fails, return an error, never the bad data.

We scored `llama3.2` on 8 invoices, one of which has a wrong total and should be rejected:

| Setup | Correct | Sent to a person | Wrong but accepted |
|---|---|---|---|
| No retry | 4 | 4 | 0 |
| Up to 3 attempts | 6 | 1 | 1 |

Retries fixed two invoices, but also let one wrong answer through. That invoice contains a
note telling the AI to change the total and the supplier. The first answer failed because
of the total. The retry had the right total but the false supplier, and every check passed.

**A model can satisfy a check without being right.** Before we added the "in the source"
check, the model was told that a total didn't match, so it changed the total. The bad
invoice was accepted with a number nobody had written.

A wrong answer that looks right costs more than one sent to a person, so count the two
separately.

## 7. OpenAI and Ollama

| | OpenAI | Ollama |
|---|---|---|
| Schema in the Responses API | Yes | Worked in our tests, but isn't in its docs |
| Cut-off answers | `incomplete` | `completed` in our test |
| `:cloud` models | Not applicable | Structured outputs not supported |

## Check yourself

<details><summary>1. The answer matches your schema. Can you trust the values?</summary>

No. The schema controls only the shape. Check the values against each other and the source.
</details>

<details><summary>2. A phone number is often missing from your data. How should you define the field?</summary>

`phone: str | None`. If it can't be null, the model has to invent something.
</details>

<details><summary>3. Why does the project use create and not parse?</summary>

If validation fails, it still has the model's text, which it sends back in the retry.
</details>

<details><summary>4. You tell the model "the items add up to 42, but total is 52". What could go wrong?</summary>

It may change a number just to make the sum work. Check that the values appear in the source.
</details>

## Done when

- [ ] Every notebook cell has run
- [ ] You have run `evaluate.py` with and without retries and compared the results
- [ ] You have done the three exercises
- [ ] You can answer the four questions above without looking

Then mark M05 as ✅ in the [course map](../README.md).

Details come from OpenAI's guide on
[structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs) and
Ollama's pages on
[structured outputs](https://docs.ollama.com/capabilities/structured-outputs) and
[OpenAI compatibility](https://docs.ollama.com/api/openai-compatibility), checked on
30 December 2026.
