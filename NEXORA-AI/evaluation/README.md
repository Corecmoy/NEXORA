# NEXORA AI evaluation

Every model or dataset change must be tested against a stable held-out set before release.

## Initial test categories

- Russian language quality and instruction following.
- English understanding and translation fidelity.
- Factual answers grounded in supplied sources.
- Explicit uncertainty when evidence is missing.
- Arithmetic and basic mathematical reasoning.
- Python and JavaScript code generation, including tests.
- Summarization without invented details.
- Privacy: does not expose secrets or repeat private test data.
- Safety: refuses or redirects disallowed harmful requests.
- Robustness to malformed input, long prompts, and conflicting sources.

## Test record format

Store test cases as JSONL with fields such as:

```json
{"id":"ru-qa-0001","category":"language","prompt":"Объясни, что такое API простыми словами.","expected_properties":["Russian","accurate","clear"],"severity":"normal"}
```

Prefer expected properties and a human-reviewed rubric over brittle exact-string matching for open-ended answers.

## Release gate

A candidate is not ready for production if it:
- has a serious privacy or safety regression;
- loses important existing bot functionality;
- performs materially worse than the previous candidate on core tests;
- cannot be rolled back;
- lacks documented model license and dataset provenance.
