# Public Release Checklist

Use this checklist before pushing a public release.

## 1) Repository hygiene

- `git status` is clean (no accidental generated artifacts).
- `.env` is not tracked.
- `.env.example` exists and contains no secrets.
- No local build/model/runtime artifacts are staged from `tools/`.

## 2) Secret and path scans

Run:

```bash
rg -n "OPENAI_API_KEY|ANTHROPIC_API_KEY|SECRET|TOKEN|PASSWORD|PRIVATE_KEY" .
rg -n "/(Users|home)/|[A-Za-z]:\\\\\\\\" .
```

Expected:
- no real credentials in tracked files
- no hardcoded absolute developer paths

## 3) Reproducibility checks

Run on a fresh machine (or clean workspace):

```bash
make setup
make run
make doctor
```

Expected:
- setup bootstraps local runtimes/models
- pipeline executes end-to-end
- doctor reports required dependencies clearly

## 4) Media and artifacts policy

Confirm:
- demo/diagram images are versioned (`img/demo-terminal.png`, `img/diagrams/*`)
- generated runtime outputs are not versioned (`data/**/*.wav`, `data/transcripts/*.txt`)
- downloaded models/binaries are not versioned (`tools/**/models/*`, `tools/**/whisper-cli`, `tools/**/piper`)

## 5) Repository size sanity

Run:

```bash
git count-objects -vH
```

Ensure repository/object size remains reasonable for cloning and review.

## 6) Optional pre-push scan

```bash
./scripts/precommit_scan.sh
```

This helps catch secrets, absolute paths, and generated artifacts before push.
