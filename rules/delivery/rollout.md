# Staged rollouts

- Define success metrics, alert thresholds, and rollback criteria before release. Distinguish warning signals from regressions that require rollback. [LaunchDarkly][rollout]
- Start with a small group. Monitor each stage before increasing exposure. When rollback criteria are met, stop expansion and disable the flag or revert to the previous version. [LaunchDarkly][rollout] · [AWS][rollback]
- Include the flag if applicable, monitored metrics, and rollback steps in the release handoff. [LaunchDarkly][rollout]

Sources reviewed 2026-12-24.

[rollout]: https://github.com/launchdarkly/ai-tooling/blob/main/skills/feature-flags/launchdarkly-guarded-rollout/SKILL.md
[rollback]: https://aws.amazon.com/builders-library/ensuring-rollback-safety-during-deployments/
