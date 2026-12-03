import argparse
import json
import subprocess


SUPPORT_URL = "https://panghuli-studio.github.io/.github/sponsor/"


def gh(*args):
    result = subprocess.run(["gh", *args], check=True, capture_output=True, text=True)
    return json.loads(result.stdout)


def graphql(query):
    result = gh("api", "graphql", "-f", "query=" + query)
    if result.get("errors"):
        raise RuntimeError(result["errors"])
    return result["data"]


def reconcile(apply, owners, include_private=False, include_forks=False):
    for owner in owners:
        repos = gh("repo", "list", owner, "--limit", "1000", "--json", "name,isArchived,isPrivate,isFork")
        repos = [r for r in repos if not r["isArchived"]
                 and (include_private or not r["isPrivate"])
                 and (include_forks or not r["isFork"])]
        for offset in range(0, len(repos), 20):
            batch = repos[offset:offset + 20]
            fields = [f'r{i}:repository(owner:{json.dumps(owner)},name:{json.dumps(r["name"])}){{id hasSponsorshipsEnabled fundingLinks{{url}}}}' for i, r in enumerate(batch)]
            data = graphql("{" + " ".join(fields) + "}")
            for i, repo in enumerate(batch):
                state = data[f"r{i}"]
                name = owner + "/" + repo["name"]
                if SUPPORT_URL not in [link["url"] for link in state["fundingLinks"]]:
                    print(name, "skipped: no shared funding link")
                    continue
                if state["hasSponsorshipsEnabled"]:
                    print(name, "enabled")
                    continue
                print(name, "enable" if apply else "would enable")
                if apply:
                    query = 'mutation{updateRepository(input:{repositoryId:' + json.dumps(state["id"]) + ',hasSponsorshipsEnabled:true}){repository{hasSponsorshipsEnabled}}}'
                    assert graphql(query)["updateRepository"]["repository"]["hasSponsorshipsEnabled"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Preview or enable sponsor buttons for repositories using the shared funding link.")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--owner", action="append", help="Limit to this owner; repeat for multiple owners. Defaults to panghuli-studio and phenix3443.")
    parser.add_argument("--include-private", action="store_true")
    parser.add_argument("--include-forks", action="store_true")
    args = parser.parse_args()
    reconcile(args.apply, args.owner or ("panghuli-studio", "phenix3443"), args.include_private, args.include_forks)
