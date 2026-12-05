---
name: ship-rebase
description: Rebase an existing open PR onto its current base, resolve conflicts, push the rebased branch, and monitor and repair its checks. Use when the user invokes ship-rebase or requests this complete workflow for an existing PR.
user-invocable: true
---

# Ship Rebase

Use `/ship-rebase` with an open PR or infer it from the current branch when
unambiguous. Invocation authorizes rebase, protected pushes, and scoped CI repairs.
Merging and deployment require a separate request.

1. Verify the local branch owns the PR and includes its published head. Record
   that SHA and rebase onto the PR's configured base with the
   [rebase helper](../pull-request/scripts/rebase-before-push.py) with explicit
   `--remote` and `--base-branch`, or the [GitButler workflow](../gitbutler-cli/SKILL.md).
   Preserve unrelated work and the PR's commit structure.
2. Use [resolve-merge-conflicts](../resolve-merge-conflicts/SKILL.md) for conflict
   inspection and verification. Continue this rebase after verified resolutions
   and pause if the resolution requires a decision. Verify the diff and run checks.
3. Push only to the existing PR's head repository and branch. Use a lease tied
   to the recorded SHA for rewrites and stop if the remote head has moved.
   Follow [monitor-pr](../monitor-pr/SKILL.md) on the verified published SHA,
   using the same PR base and push protection for repair pushes.
