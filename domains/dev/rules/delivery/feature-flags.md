# Feature flags

- Ship new behavior behind a release flag that defaults to off. Keep the existing behavior available while the flag is off. [LaunchDarkly][flags] · [Pete Hodgson][toggles]
- Test both states. Verify that turning the flag off restores previous behavior without redeploying. [Pete Hodgson][toggles] · [LaunchDarkly][flags]

Sources reviewed 2026-12-24.

[flags]: https://launchdarkly.com/blog/what-are-feature-flags/
[toggles]: https://martinfowler.com/articles/feature-toggles.html
