#!/usr/bin/env python3
"""Read checks for one expected GitHub PR head; never mutate the PR."""

import argparse
import json
import subprocess
import sys
from urllib.parse import urlsplit


def check_status(check):
    if check["__typename"] == "CheckRun":
        state = check["status"]
        if state in {"QUEUED", "IN_PROGRESS", "WAITING", "PENDING", "REQUESTED"}:
            bucket = "pending"
        elif state == "COMPLETED":
            state = check["conclusion"]
            if state in {"SUCCESS", "NEUTRAL", "SKIPPED"}:
                bucket = "pass"
            elif state in {
                "FAILURE",
                "TIMED_OUT",
                "CANCELLED",
                "ACTION_REQUIRED",
                "STARTUP_FAILURE",
                "STALE",
            }:
                bucket = "fail"
            else:
                raise ValueError(f"Unknown check conclusion: {state}")
        else:
            raise ValueError(f"Unknown check status: {state}")
        name, link = check["name"], check.get("detailsUrl")
    elif check["__typename"] == "StatusContext":
        state = check["state"]
        if state in {"PENDING", "EXPECTED"}:
            bucket = "pending"
        elif state == "SUCCESS":
            bucket = "pass"
        elif state in {"ERROR", "FAILURE"}:
            bucket = "fail"
        else:
            raise ValueError(f"Unknown status context state: {state}")
        name, link = check["context"], check.get("targetUrl")
    else:
        raise ValueError(f"Unknown check type: {check['__typename']}")
    return {"name": name, "state": state, "bucket": bucket, "link": link}


def snapshot(pr, sha):
    if pr["state"] not in {"OPEN", "CLOSED", "MERGED"}:
        raise ValueError(f"Unknown PR state: {pr['state']}")
    if pr["headRefOid"] != sha:
        raise ValueError(
            "PR head changed; reconcile branch ownership before continuing."
        )
    checks = [check_status(check) for check in (pr["statusCheckRollup"] or [])]
    buckets = {check["bucket"] for check in checks}
    if pr["state"] != "OPEN":
        status = "closed"
    elif "fail" in buckets:
        status = "failed"
    elif not checks or "pending" in buckets:
        status = "pending"
    else:
        status = "passed"
    return {"url": pr["url"], "head": sha, "status": status, "checks": checks}


BASE_QUERY = """
query($owner: String!, $repo: String!, $ref: String!, $oid: GitObjectID!) {
  repository(owner: $owner, name: $repo) {
    ref(qualifiedName: $ref) {
      branchProtectionRule { requiresStatusChecks }
    }
    object(oid: $oid) {
      ... on Commit { statusCheckRollup { state } }
    }
  }
}
"""


def gh_json(*args):
    response = subprocess.run(
        ["gh", *args],
        check=True,
        text=True,
        capture_output=True,
        timeout=60,
    )
    return json.loads(response.stdout)


def has_ci(pr):
    url = urlsplit(pr["url"])
    owner, repo, _, _ = url.path.strip("/").split("/")
    pages = gh_json(
        "api",
        "--hostname",
        url.hostname,
        f"repos/{owner}/{repo}/actions/workflows?per_page=100",
        "--paginate",
        "--slurp",
    )
    if any(w["state"] == "active" for page in pages for w in page["workflows"]):
        return True
    base = gh_json(
        "api",
        "--hostname",
        url.hostname,
        "graphql",
        "-f",
        f"query={BASE_QUERY}",
        "-f",
        f"owner={owner}",
        "-f",
        f"repo={repo}",
        "-f",
        f"ref=refs/heads/{pr['baseRefName']}",
        "-f",
        f"oid={pr['baseRefOid']}",
    )["data"]["repository"]
    rule = base["ref"]["branchProtectionRule"]
    return (
        bool(rule and rule["requiresStatusChecks"])
        or base["object"]["statusCheckRollup"] is not None
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pr", help="PR number or URL")
    parser.add_argument(
        "--commit", required=True, help="Full expected published head SHA"
    )
    args = parser.parse_args()
    pr = gh_json(
        "pr",
        "view",
        args.pr,
        "--json",
        "url,state,headRefOid,statusCheckRollup,baseRefName,baseRefOid",
    )
    result = snapshot(pr, args.commit)
    if result["status"] == "pending" and not result["checks"] and not has_ci(pr):
        result["status"] = "no_ci"
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (
        subprocess.SubprocessError,
        ValueError,
        OSError,
        KeyError,
        TypeError,
    ) as error:
        print(getattr(error, "stderr", None) or str(error), file=sys.stderr)
        sys.exit(1)
