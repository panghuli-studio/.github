# Repository README format

README pages use the centered title, description, navigation and badge grouping seen in [LobeHub](https://github.com/lobehub/lobehub). Project text, screenshots, commands and license notices remain specific to each repository. The template consists of GitHub-supported Markdown, HTML links and Shields.io badges; it requires no frontend runtime. Use each project's own logo where available, otherwise the studio avatar.

## Sections

1. Shared header: logo, project title, one-line description, navigation, verified badges.
2. Overview: scope, capabilities, screenshots and limitations.
3. Quick start: existing installation and first-run instructions.
4. Usage: project-specific features and workflows.
5. Development: existing build, testing, architecture and deployment guidance.
6. Documentation: links to detailed material.
7. Contribution and license information, where applicable.
8. Support: direct GitHub Sponsors, PayPal, WeChat and Alipay links for public studio projects.

Omit sections without source material. Do not invent installation commands, maturity claims, license terms, screenshots or successful checks. Preserve existing heading anchors when moving sections. Forks keep their upstream authorship, documentation, licensing and funding links; studio links must clearly identify studio maintenance. Private/client documentation does not receive public fundraising buttons.

## Maintenance

GitHub can treat files named `readme.*` inside `.github/` as the repository homepage README, regardless of their extension. The metadata filename must remain `studio-readme.json`.

Each adopted repository stores its title, description, navigation and badges in `.github/studio-readme.json`. Content between `studio-header` and `studio-support` markers is rendered from this directory. All text outside those two marked blocks is edited in the project repository.

Repositories whose policies reserve `.github/` for owner-approved guardrail changes can store the same metadata in root `studio-readme.json`. Keep exactly one configuration in each repository; duplicate or missing configurations are rejected. Both locations are included by `--all`.

From a checkout of this repository:

```sh
python3 scripts/render-readme.py /absolute/path/to/project
python3 scripts/render-readme.py /absolute/path/to/project --check
python3 scripts/render-readme.py /absolute/path/to/checkouts --all
python3 scripts/render-readme.py /absolute/path/to/checkouts --all --check
```

Run `python3 -m unittest discover tests` after changing the renderer or header template; it checks that rendered output stays unchanged after Prettier formatting.

The renderer updates only existing marked blocks and refuses missing or repeated markers. `--all` updates every adopted repository directly under a common checkout directory in one command. After changing a shared template, run the renderer, review the diffs and submit PRs. GitHub does not inherit README files or run embedded webpage scripts. Its Sponsor dialog remains controlled by GitHub; the README links open their payment destination directly.

WeChat and Alipay use the existing `?open=wechat` and `?open=alipay` entry points to display the QR dialog directly. Linking to a Release download URL would download an attachment rather than display a payment page.

The payment destinations are shared with `docs/sponsor/config.js`. Update both when changing a recipient. QR codes remain release assets. Shared template changes never rewrite project content, permissions or repository visibility.
