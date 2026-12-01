# Panghuli Studio community files

This repository owns the public organization profile and shared contribution, issue, pull request, and security reporting guidance. Repository-specific instructions take precedence.

- `profile/README.md`: public organization homepage.
- `CONTRIBUTING.md` and `SECURITY.md`: shared contribution and private vulnerability reporting guidance.
- `.github/`: default Issue and PR templates, plus ownership of this repository.
- `.github/FUNDING.yml`: default sponsor links for repositories without their own funding configuration.
- [Support page](https://panghuli-studio.github.io/.github/sponsor/): GitHub Sponsors and payment QR codes, shared with `phenix3443` repositories. QR images are release assets, not tracked Git files.
- `studio.json`: organization identity, public repository descriptions, and the free security baseline.
- `.github/workflows/secret-scan.yml`: reusable gitleaks scan for pull requests and pushes; usage in [docs/secret-scan.md](docs/secret-scan.md).

## Administration

Use Python 3 and GitHub CLI authenticated as `phenix3443`. Preview with `python3 scripts/configure-studio.py`; apply with `python3 scripts/configure-studio.py --apply`. The script reads the declaration, updates changed metadata, applies free security features to active repositories, and verifies the result. Archived repositories and repository visibility are left unchanged. Private repositories receive Dependabot alerts; paid private code and secret scanning are not enabled.

Update the declaration in a PR before changing the corresponding GitHub setting. Keep credentials, private project metadata, and runtime inventory out of this public repository.

## Sponsorship maintenance

The compact donation page is in `docs/sponsor/`, based on TipFrame 2.0.0; attribution and modifications are recorded in its `THIRD_PARTY_NOTICES.md`. Its configuration supplies GitHub Sponsors and PayPal links, plus WeChat and Alipay QR dialogs. GitHub Pages serves the `docs/` directory; `docs/.nojekyll` preserves the static files. Update `docs/sponsor/config.js` to change payment destinations. PayPal is https://paypal.me/phenix3443.

The `support` release remains available as a QR-only page and asset host. Original images are `wechat.jpg` and `alipay.jpg`; square previews are `wechat-qr.png`, `alipay-qr.png`, and `github-sponsors-qr.png`. Preview images were generated with qrcode 1.5.4 and decoded again to verify that their destinations exactly match the originals or the GitHub Sponsors URL. When changing a payment QR, replace both its original and preview assets and verify the destination before publication. GitHub's image proxy and previously downloaded copies may retain images after removal. Do not add QR images or their payment payloads to Git history. Keep the release editable; do not enable immutable releases for these assets.

The organization default applies to repositories without their own `.github/FUNDING.yml`. Repository-specific funding files override it. The personal account's default is maintained in `phenix3443/.github/.github/FUNDING.yml`; keep its links pointed to the same support page.

Sponsor-button visibility is a separate repository setting. Run `python3 scripts/configure-sponsorship.py` to preview, then add `--apply` to enable it for active public non-fork repositories in both accounts that already resolve to the shared support URL. The script preserves other funding configurations and verifies each changed setting. Run it again after creating repositories; a parsed funding link alone does not prove the button is visible.

## Repository README format

The shared [README templates](templates/readme/README.md) define centered project headers and direct support buttons. Project-specific content stays in each repository. `scripts/render-readme.py` updates only the two marked shared blocks using the target repository’s `.github/readme.json`; pass `--check` to verify synchronization.
