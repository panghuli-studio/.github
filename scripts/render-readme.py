import argparse
import html
import json
import re
from pathlib import Path
from string import Template


TEMPLATES = Path(__file__).resolve().parents[1] / "templates" / "readme"


def replace_block(text, name, replacement):
    start = f"<!-- studio-{name}:start -->"
    end = f"<!-- studio-{name}:end -->"
    if text.count(start) != 1 or text.count(end) != 1:
        raise ValueError(f"Expected exactly one {name} block")
    left = text.index(start)
    right = text.index(end, left) + len(end)
    return text[:left] + replacement.strip() + text[right:]


def render(checkout, check):
    configs = [path for path in (checkout / ".github" / "studio-readme.json", checkout / "studio-readme.json") if path.is_file()]
    if len(configs) != 1:
        raise ValueError("Expected exactly one studio-readme.json configuration")
    config = json.loads(configs[0].read_text())
    readme = checkout / config.get("readme", "README.md")
    original = readme.read_text()
    values = {key: html.escape(config[key], quote=True) for key in ("title", "description")}
    values["logo"] = html.escape(config.get("logo", "https://avatars.githubusercontent.com/u/314172019?v=4"), quote=True)
    values["navigation"] = " · ".join(f'<a href="{html.escape(url, quote=True)}">{html.escape(label)}</a>' for label, url in config["navigation"].items())
    values["badges"] = "\n".join(f'<a href="{html.escape(b["url"], quote=True)}"><img src="{html.escape(b["image"], quote=True)}" alt="{html.escape(b["label"], quote=True)}"></a>' for b in config.get("badges", []))
    header = Template((TEMPLATES / "header.html").read_text()).substitute(values)
    # An empty optional field leaves consecutive blank lines, which Prettier collapses and --check then reports.
    header = re.sub(r"\n{3,}", "\n\n", header)
    updated = replace_block(original, "header", header)
    if not config.get("private", False):
        updated = replace_block(updated, "support", (TEMPLATES / "support.html").read_text())
    if check:
        if updated != original:
            raise SystemExit("README shared blocks are out of date")
    else:
        readme.write_text(updated)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Update shared README blocks while preserving project content.")
    parser.add_argument("checkout", type=Path)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--all", action="store_true", help="Render adopted repositories directly inside checkout")
    args = parser.parse_args()
    root = args.checkout.resolve()
    targets = sorted({p.parents[1] for p in root.glob("*/.github/studio-readme.json")} | {p.parent for p in root.glob("*/studio-readme.json")}) if args.all else [root]
    if not targets:
        raise SystemExit("No adopted README configurations found")
    for target in targets:
        render(target, args.check)
        print(target.name, "checked" if args.check else "updated")
