# Propose version changes

The studio checks enrolled repositories every two hours. [Release Please](https://github.com/googleapis/release-please-action) opens or refreshes one PR for qualifying changes on `main`. Maintainers review and merge it manually. Check the project's own deployment triggers before merging.

## Enroll a repository

1. Verify the default branch is `main` and identify the last commit included in the current version. Review existing version automation and downstream release triggers.
2. Commit the two files below at the repository root. Use the actual version and a full commit SHA in the main branch history within the search depth (500 commits by default). For the simple strategy, keep `version.txt` in sync.
3. Ask a studio administrator to authorize the repository for the release App and add its exact name to the central target list. The administrator can run a manual check. Keep App authentication in the central workflow.
4. Coordinate the removal of any previous version proposal caller and its identity policy during migration. Keep a release review reminder only where a separate manual decision is still needed.

`release-please-config.json`

```json
{
  "bootstrap-sha": "<replace with full baseline SHA>",
  "separate-pull-requests": false,
  "packages": {
    ".": {"release-type": "simple"}
  }
}
```

`.release-please-manifest.json`

```json
{".": "1.2.3"}
```

For multiple packages, match every [configured path](https://github.com/googleapis/release-please/blob/main/docs/manifest-releaser.md) to a manifest version. Keep the combined branch and standard labels. Reserve `release-please--branches--main` for the App. Disable auto-merge for version PRs.

## Verify a proposal

Merge a qualifying change such as a `fix:` or `feat:` PR. Inspect the App author, package versions, changelog and final checks. Release Please reads its configuration from the target branch. A second commit on the proposal records the covered main commit as `last-release-sha`. Group PR checks by PR number and cancel superseded runs. Review the final head and preserve the boundary commit when merging. Use a `chore:` merge title for version changes.

With publication skipped, Release Please leaves the pending label in place. The next central check removes `autorelease: pending` from merged proposals owned by this App so new changes can be proposed. Closing a proposal without merging leaves the previous baseline intact. An unmerged proposal may return after a later check.

If checks report an unexpected owner or changed base, inspect the reserved branch before retrying. Correct the configuration or access and ask a studio administrator to run another check. To stop proposals, have the administrator remove the repository from the target list and review App access.
