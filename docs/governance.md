# Studio repository governance

| Responsibility | Source and scope |
| --- | --- |
| Issues and pull requests | Organization defaults in .github. A local issue template directory replaces the inherited set. |
| Contributions and security | CONTRIBUTING.md and SECURITY.md. Project policies take precedence. |
| Public profile | profile/README.md. Only link public projects here. |
| Automation | [Release review](release-review.md) and [secret scanning](secret-scan.md) use reusable workflows. Each repository opts in with a caller. |
| Default branches | Organization rulesets select compatible repositories. Require a PR, block force pushes and deletion. Keep stricter project checks and review requirements. |
| Credentials | Share only validated common settings with selected repositories. Keep signing material in protected project environments. Use short-lived workload identity where supported. |
| Ownership and instructions | The sync tool preserves existing CODEOWNERS and updates only the marked section in AGENTS.md. |
| New projects | Use the private studio template. Confirm owners, supported clients, required checks and publication permissions before enabling release jobs. |

## Review a change

Run `python3 scripts/sync-governance.py /path/to/worktree` for a preview. Fetch first and use a clean task branch at the default branch tip. Add `--apply` to write the files. Review the diff, run project checks and open a PR. Use a full checkout or include all three possible CODEOWNERS locations in sparse checkouts. Existing local policy and ownership remain authoritative.

Check workflows, external mirroring, recently automated pushes and deploy keys before adding repositories to the branch ruleset. Keep archives and upstream forks out. Confirm effective branch rules after changes. Test reusable workflows on a real merge and inspect the resulting comment. Revert the caller or managed block via PR to roll back. For ruleset changes, remove the affected repository from the new ruleset and verify its original controls.

Never copy secret values into this repository. Record variable names and access scopes in private operating notes. A shared name alone does not prove credentials are interchangeable.
