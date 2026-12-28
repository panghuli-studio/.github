# Release review

Choose **Panghuli Studio release review** under Actions → New workflow. Keep one group per existing release entry and replace the example paths. A trailing slash matches a directory, a bare path matches one file and `*` covers all changes. Include shared libraries, build inputs and lockfiles. Set the optional runner label to a trusted runner available to private repositories. Public callers should use GitHub-hosted runners.

After a PR merges into the default branch, the caller requests a review in one English PR comment. Links open the existing release workflows. Check the exact merged commit, version, pending submissions and platform permissions before dispatch. A missing path match still prompts manual review. Renames include both paths. Incomplete file lists require review of every target.

The default branch push resolves merged PRs through the commit API. Direct pushes without a merged PR do nothing. The caller grants read access to contents and write access to pull requests. The shared job never checks out PR code or forwards release credentials. Enable Actions and allow the shared workflow and GitHub Script. The first merge adding a caller may predate its event subscription. Verify the next merge and rerun its job to check for duplicates. Remove the caller to unsubscribe.
