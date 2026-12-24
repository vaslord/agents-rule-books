# Backward-compatible migrations

- Keep the schema compatible with both the previous and new application versions. Verify upgrade and rollback against the migrated schema. [AWS][rollback]
- Stop using obsolete fields first. Defer destructive changes to a separate release after the rollback window closes. [GitLab][columns] · [AWS][rollback]

Sources reviewed 2026-12-24.

[rollback]: https://aws.amazon.com/builders-library/ensuring-rollback-safety-during-deployments/
[columns]: https://docs.gitlab.com/development/database/avoiding_downtime_in_migrations/#dropping-columns
