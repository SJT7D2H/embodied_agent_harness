# ADR-010: Publishing and CI access for the public repository

- Date: 2026-12-14 · Status: **accepted** (owner chose a public repository)
- Phase: 0 (step 0.6)
- Supersedes: none

## Context

Phase 0 produced a clean, all-English repository on `main` (HEAD `4ee517a`) but no remote. The owner
asked for a **public** GitHub repository named `embodied_agent_harness` and authorised control of the
real desktop to create it. Publishing needs a credential that can push commits (including
`.github/workflows/ci.yml`) from the WSL working copy.

The normal interactive route failed repeatedly before any credential existed: the GitHub connector's
tools were not mounted in this runtime, and `gh auth login --web` returned `slow_down` on six
different device codes (PF-0-25). A working route had to be chosen without a PAT.

## Options considered

| Option | Can push workflow files | Setup cost | Blast radius if leaked | Outcome |
| --- | --- | --- | --- | --- |
| `gh auth login` device flow | yes (`workflow` scope requested) | one browser approval | account-wide token in `~/.config/gh` | blocked: `slow_down`, no token ever persisted |
| Personal access token (classic or fine-grained) | only with `workflow` scope | create token in UI, paste into WSL | account-wide, long-lived | not chosen: broader than the task needs |
| Repo-scoped deploy key, **write** enabled | yes (push is a normal git push) | one `ssh-keygen` + one settings page | only `SJT7D2H/embodied_agent_harness` | **chosen**; first push `4ee517a` succeeded |
| GitHub App installation token | yes with permissions | app creation + installation | installation-wide | overkill for one repository |

## Decision

**Public repository `SJT7D2H/embodied_agent_harness`, reached over SSH with a repo-scoped Ed25519
deploy key that has write access.** The private key lives at `~/.ssh/id_ed25519_harness` in WSL and
is selected per-repository with
`git config core.sshCommand "ssh -i /home/sjt/.ssh/id_ed25519_harness -o IdentitiesOnly=yes"`.
No PAT and no account-wide OAuth token were created. CI authenticates to GitHub through
`GITHUB_TOKEN`, which Actions provides automatically, so the workflow file needs no secret.

Public rather than private was an owner decision, not a platform limit: GitHub Free allows
unlimited private repositories, but only public repositories get unmetered Actions minutes; private
repositories on Free have a 2,000-minute monthly allowance.

## Evidence

- Repository: <https://github.com/SJT7D2H/embodied_agent_harness> (created 2026-12-14, public).
- Deploy key `harness-wsl-deploy-key`, SHA256 `JwtteANLkgX5wQW7D0iqXIF2l44T7dM0tsJmV+aF38s`,
  read/write, added 2026-12-14; shown as "Never used — Read/write" immediately after creation, then
  used by the first push.
- First push `4ee517a`; CI failure fixed by `adb654f`; green run
  <https://github.com/SJT7D2H/embodied_agent_harness/actions/runs/49209951473>.
- Failure evidence and exact log lines: `docs/phase-0/pitfalls.md` PF-0-25, PF-0-26.

## Consequences

- **Easier:** one key opens exactly one repository; revoking it cannot break any other project; CI
  needs no user secret; pushes from WSL work with plain `git push`.
- **Harder / disclosed:** the key is passphrase-less (deploy keys cannot prompt), so it is a
  repository-scoped secret stored on this machine. If the WSL image or key is compromised, the
  attacker can write to this one repository — rotate by deleting the key in
  *Settings → Deploy keys* and generating a new pair. The key is also tied to one machine; a second
  workstation needs its own deploy key.
- Future automation that needs issues/PRs/API (not just git) will need a GitHub App or a scoped
  token; a deploy key cannot call the REST API.
