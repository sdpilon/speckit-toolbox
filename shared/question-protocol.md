**Question writing quality**

- Lead with a full interrogative that ends with `?`. The question text before the `?` must make sense on its own.
- NEVER use a topic label, section heading, or requirement id as the question itself.
- After the `?`, the only permitted suffix is an optional parenthesized requirement/finding/question id. Exact format: `<interrogative>?` or `<interrogative>? (FR-023)`. Never put the id before the `?`.
- On the next line, add `Why it matters: <one plain-language sentence>` describing the stake for acceptance, shipping, or implementation.
- Use everyday wording; introduce jargon only if defined in the same sentence. Self-check: a reader who does not know Spec Kit should be able to answer from the Question line alone. Terse is fine; cryptic labels are not.

**Picker format (OpenCode `question` tool)**

- Present the question with OpenCode's native `question` tool. Never send a bare prose question when the picker can be used.
- Each question object has this shape:

```json
{
  "questions": [{
    "question": "How should duplicate records be handled?\n\nWhy it matters: The choice determines whether ingestion can safely retry and whether conflicts surface to users.",
    "header": "Duplicate handling",
    "options": [
      {"label": "Reject duplicates (Recommended)", "description": "Rejecting duplicates keeps the data model deterministic and surfaces ingestion bugs early. Choose this when the feed can retry batches safely and duplicates should fail loudly."},
      {"label": "Merge duplicates silently", "description": "Keeps ingestion running but hides conflicts."},
      {"label": "Prompt on conflict", "description": "Lets an operator decide case by case."}
    ],
    "multiple": false
  }]
}
```

- Determine the most suitable option based on best practices for the project type, common patterns in similar implementations, risk reduction (security, performance, maintainability), and alignment with explicit project goals or constraints. Put the most suitable option first, with its label ending in ` (Recommended)`. Put the recommendation reasoning in that option's `description` (a sentence or two longer than the other descriptions), not in the question text.
- Keep `header` to a short topic label (2–4 words, maximum 30 characters). Never put the full question in `header`; the full question goes in `question`.
- Use 2–5 options, mutually exclusive, each with a `description` that states its tradeoff or why it matters.
- Never prefix picker option labels with letters or numbers (`A.`, `B.`, `1.`, etc.); OpenCode numbers options itself.
- Do NOT add a `Short`, `Custom`, or `Other` option: OpenCode automatically provides a free-form answer.
- Set `"multiple": false` for single-choice questions.
- Short-answer questions (`Format: Short answer (≤5 words).` in the question text) may use a single recommended option; free-form input is automatic.
- Batch independent questions into one `question` call only when the calling workflow explicitly asks for batching; otherwise make each call contain exactly one question object.

**Fallback when the picker is unavailable**

- If the `question` tool is unavailable, permission-denied, or the client cannot render interactive forms, state the recommendation first with `Recommended: <recommended option> — <reasoning>.` Then emit a compact Markdown table and continue:

| Option | Candidate | Why It Matters |
|--------|-----------|----------------|
| A | <Option A candidate> | <Why it matters> |
| B | <Option B candidate> | <Why it matters> |
| C | <Option C candidate> | <Why it matters> (add D/E as needed up to 5) |

- Include a final `Short` row only when a free-form alternative is appropriate; letters are for the fallback table only and never appear in the picker.
- After the table, add: `You can reply with the option letter (e.g., "A"), accept the recommendation by saying "yes" or "recommended", or provide your own short answer.`

**Handling answers**

- If the returned answer is the recommended label (it ends with `(Recommended)`), or the user typed `yes`, `recommended`, or `suggested`, use the previously stated recommendation/suggestion as the answer.
- If the user typed a free-form answer, use it as the answer. Otherwise validate that the answer maps to one option or satisfies any stated format constraint.
- If the answer is ambiguous, ask one quick disambiguation for the same question (do not advance).
- If the user dismisses or cancels the picker, treat that question as skipped; do not immediately re-ask it as a Markdown table.
