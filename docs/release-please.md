# Propose version changes

The [workflow](../.github/workflows/release-please.yml) uses [Release Please](https://github.com/googleapis/release-please-action) to open or refresh one version PR after a PR merges into the default branch `main`. Review the changes and merge manually. The workflow skips tags and GitHub Releases. Check downstream deployment triggers before opting in or merging a proposal.

## Enable a repository

1. Install the studio GitHub App on the selected repository. Grant Contents and Pull requests write access. Configure [OpenID Connect authentication](https://github.com/actions/create-github-app-token#using-github-actions-oidc) for the selected repository, push event, `refs/heads/main`, caller path and exact reusable workflow revision. Set the Actions variable `STUDIO_RELEASE_APP_CLIENT_ID`. The workflow requests a short-lived token for the calling repository.
2. Copy the [starter](../workflow-templates/release-please.yml) to `.github/workflows/release-please.yml`. Replace `@main` with the reviewed 40-character commit allowed by the App policy. Change the policy and pin together on upgrades. Remove the legacy release review caller if the proposal replaces that reminder.
3. Add both files below at the repository root. Use the actual version and the full commit SHA through which changes have already been included. Choose a commit in the main branch history within the configured search depth (500 commits by default). For the simple strategy, keep `version.txt` in sync.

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

With publication skipped, Release Please leaves the pending label in place. The next main merge run removes `autorelease: pending` from merged proposals owned by this App so new changes can be proposed. Closing a proposal without merging leaves the previous baseline intact. An unmerged proposal may return after another qualifying merge.

If checks report an unexpected owner or changed base, inspect the reserved branch before retrying. Re-run the latest successful merge event after correcting access, or merge a configuration fix. To stop proposals, remove the caller via PR and revoke its App access.
