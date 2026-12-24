# Domain contract tests

- Test complex business rules through public interfaces. Do not mock internal modules. [Matt Pocock][tdd] · [Mocking guidelines][mocks]
- Specify the initial state, input, expected result or error, and observable side effects. [Cucumber][gherkin]

For example, retrying a successful payment with the same idempotency key and payload must return the original payment ID without a second charge. [Stripe][retry]

Sources reviewed 2026-12-24.

[tdd]: https://github.com/mattpocock/skills/blob/main/skills/engineering/tdd/SKILL.md
[mocks]: https://github.com/mattpocock/skills/blob/main/skills/engineering/tdd/mocking.md
[gherkin]: https://cucumber.io/docs/gherkin/reference/
[retry]: https://docs.stripe.com/api/idempotent_requests
