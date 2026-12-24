# End-to-end tests

- Add or update E2E tests for critical user journeys. Exercise the real system through its UI or public API and assert the user-visible outcome. [Playwright][practice] · [Anthropic][harness]
- Isolate each test's data and state. Stub only external dependencies outside the scenario. [Playwright][practice]
- Use retrying assertions with a timeout. Avoid fixed sleeps. [Playwright][assertions] · [Vercel][next]

Sources reviewed 2026-12-24.

[practice]: https://playwright.dev/docs/best-practices
[harness]: https://www.anthropic.com/research/effective-harnesses-for-long-running-agents
[assertions]: https://playwright.dev/docs/test-assertions#auto-retrying-assertions
[next]: https://github.com/vercel/next.js/blob/canary/AGENTS.md#writing-tests
