# Service contract tests

- Capture only interactions the consumer relies on. For each precondition, verify the expected interaction against the provider's implementation. [PactFlow][pact]
- Before deployment, check the candidate version against the consumer or provider versions running in the target environment. [PactFlow][pact]

Sources reviewed 2026-12-24.

[pact]: https://github.com/pactflow/pactflow-agent-skills/blob/main/plugins/swagger-contract-testing/skills/pactflow/SKILL.md#core-concepts
