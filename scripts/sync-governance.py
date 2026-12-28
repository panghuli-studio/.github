"""Preview or apply managed files in a single checked-out studio worktree."""
import argparse
from pathlib import Path
import subprocess

SOURCE = Path(__file__).resolve().parents[1] / "templates/governance"
START = "<!-- studio:governance:start -->"
END = "<!-- studio:governance:end -->"


def changes(root):
    agents = root / "AGENTS.md"
    owners = [root / p for p in (".github/CODEOWNERS", "CODEOWNERS", "docs/CODEOWNERS")]
    if any(p.is_symlink() for p in (agents, root / ".github", root / "docs", *owners)):
        raise ValueError("Refusing symlinks")
    old = agents.read_bytes() if agents.exists() else b""
    text = old.decode()
    block = (SOURCE / "agents.md").read_text().strip()
    if START in text or END in text:
        if text.count(START) != 1 or text.count(END) != 1 or text.index(START) > text.index(END):
            raise ValueError("Invalid governance markers")
        new = text[:text.index(START)] + block + text[text.index(END) + len(END):]
    else:
        new = text + ("\n\n" if text else "") + block + "\n"
    result = {}
    if new.encode() != old:
        result[agents] = new.encode()
    if not any(p.exists() for p in owners):
        result[owners[0]] = (SOURCE / "CODEOWNERS").read_bytes()
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()

    def git(*cmd):
        return subprocess.check_output(["git", "-C", root, *cmd], text=True).strip()

    if Path(git("rev-parse", "--show-toplevel")) != root:
        parser.error("Expected repository root")
    if args.apply:
        if git("branch", "--show-current") in ("", "main", "master", "dev") or git("status", "--porcelain"):
            parser.error("Use a clean task branch")
        if git("rev-parse", "HEAD") != git("rev-parse", "origin/HEAD"):
            parser.error("Start at the fetched default branch")
        meta = subprocess.check_output(["gh", "repo", "view", "--json", "owner,isArchived,isFork",
                                        "--jq", "[.owner.login,.isArchived,.isFork]|@tsv"], cwd=root, text=True)
        if meta.strip() != "panghuli-studio\tfalse\tfalse":
            parser.error("Only active first-party repositories")
    for path, data in changes(root).items():
        print(path.relative_to(root))
        if args.apply:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(data)
