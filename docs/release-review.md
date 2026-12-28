# Release review

Choose **Panghuli Studio release review** under Actions → New workflow. Keep one group per existing release entry and replace the example paths. A trailing slash matches a directory, a bare path matches one file and `*` covers all changes. Include shared libraries, build inputs and lockfiles.

## Runner selection

The job accepts pushes to the default branch. It ignores branch deletion and tags. For a private, non-fork studio repository, grant the caller access to a trusted runner group and select it for the organization Actions variable `STUDIO_REVIEW_RUNNER`. Use a single runner label as the value. Keep this variable at the organization level because repository variables take precedence. Check both the selected repositories and runner group access when adding a caller.

The default is `ubuntu-latest` when the variable is empty or unavailable. Public repositories, forks and external callers always use `ubuntu-latest`. An unavailable runner with a configured label leaves the job queued. Remove the caller from the variable's scope to return it to hosted runners, then verify billing capacity before the next merge.

## Comment behavior

After a PR merges into the default branch, the caller requests a review in one English PR comment. Links open the existing release workflows. Check the exact merged commit, version, pending submissions and platform permissions before dispatch. A missing path match still prompts manual review. Renames include both paths. Incomplete file lists require review of every target.

The default branch push resolves merged PRs through the commit API. Direct pushes without a merged PR do nothing. The caller grants read access to contents and write access to pull requests. The shared job never checks out PR code or forwards release credentials. Enable Actions and allow the shared workflow and GitHub Script. The first merge adding a caller may predate its event subscription. Verify the runner and comment on the next merge. Remove the caller to unsubscribe.
