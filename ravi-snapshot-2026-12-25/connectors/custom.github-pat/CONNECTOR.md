# GitHub (Hadi's fine-grained token)

- `custom.github-pat` connects Muse to the GitHub REST API with Hadi's fine-grained personal access token. Use it for writes (branches, commits, pull requests) to `hadi-nayebi/hadosh-production-contexts` without a per-call approval card. It calls only `api.github.com` and `uploads.github.com`.

- The one helper is `~/workspace/custom-connectors/custom.github-pat/bin/gh_api.py`. It does raw REST calls, a one-commit multi-file push through the Git Data API, and pull request creation.

- Verified Dec 23, 2026: the token reaches `hadi-nayebi/hadosh-production-contexts` with push rights. The first call in that session showed one approval card, and later calls ran without one.

## Connect

- The connection was registered with these details. Reuse them to reconnect:

```json
{
  "provider": "github-pat",
  "auth_scheme": "api_key",
  "placement": "bearer_header",
  "api_hosts": ["api.github.com", "uploads.github.com"]
}
```

- Prove access with a harmless read before the first change:

```text
python3 ~/workspace/custom-connectors/custom.github-pat/bin/gh_api.py get /repos/hadi-nayebi/hadosh-production-contexts
```

## Credentials

- The registered connection holds the credential. The helper imports `/opt/muse/skills/custom-connector-setup/bin/dynamic_credentials.py`, which places a surrogate in the Authorization header. Muse swaps in the real token only on a request to a registered host.

- Never put a key, token, password or cookie in this doc, a helper, a command argument, an environment variable or a log. Never ask the user to paste one in chat.

- Keep redirects disabled on authenticated requests.

- On a 401 or 403, confirm the helper attached the credential and the host is registered. Only when a request that carried it is still rejected, call `credentials.request_api_access` with the details above and `"reconnect": true`.

## Raw REST call

- Read or change anything the token allows. Paths start with `/repos/...`. Pass a JSON body file for writes.

```text
python3 ~/workspace/custom-connectors/custom.github-pat/bin/gh_api.py get /repos/hadi-nayebi/hadosh-production-contexts/pulls/78
python3 ~/workspace/custom-connectors/custom.github-pat/bin/gh_api.py patch /repos/OWNER/REPO/pulls/N --json body.json
```

## Commit files to a branch

- Create the branch from `--base` when it does not exist, upload every file as a blob (binary is fine, under 100 MB each), make one commit and fast-forward the branch. This never force-pushes.

```text
python3 ~/workspace/custom-connectors/custom.github-pat/bin/gh_api.py commit --repo hadi-nayebi/hadosh-production-contexts --branch BRANCH --base codex/direction-blender-unit-05 -m "message" --file /local/path:repo/path [--file ...] [--delete repo/path]
```

- Read the printed `commit` SHA and keep it for the pull request description.

## Open a pull request

```text
python3 ~/workspace/custom-connectors/custom.github-pat/bin/gh_api.py pr --repo hadi-nayebi/hadosh-production-contexts --head BRANCH --base codex/direction-blender-unit-05 --title "Title" --body-file /path/body.md --draft
```

## Recover from errors

- HTTP 422 on a ref update means the branch moved. Read the ref again and rebuild the commit on the new head instead of forcing.

- After a failed or timed-out change, read the current ref or pull request before trying again, because the first request may have completed.

- Stop on HTTP 429 or a secondary rate limit message.

## Limits

- Files over 100 MB cannot go through the blob API. Put those in the Drive cut folder and list their SHA-256 in the repo.

- Untested: Git LFS uploads and release assets.

## Related skills

- [Section Zero unit upgrade](~/workspace/custom-skills/section_zero_unit_upgrade/SKILL.md)

- Use `muse.skill_search` to find other skills and `muse.connector_search` to find other connectors.
