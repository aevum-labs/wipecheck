# wipecheck

**Status: 0.1.0-dev, unreleased.**

wipecheck is a deletion-verification CLI. Given a set of subject tokens and a
list of storage surfaces (a Chroma directory, a file tree, JSONL logs, a
Qdrant collection), it scans the RAW records beneath any framework API and
emits a plain-text absence/residual report, so you can check whether data you
believe was deleted is still visible anywhere in storage.

## Quickstart

The synthetic demo seeds a tiny Chroma directory, a file tree, and a JSONL
log with planted residuals for the tokens `charlie` and `alice`, run from the
repo root:

```console
$ python examples/demo_seed.py
seeded demo data in /workspace/wipecheck/examples/demo_data
$ wipecheck scan -c examples/demo.yaml
wipecheck scan: scan
  chroma:examples/demo_data/chroma_db: 2 residual(s) / 4 row(s) scanned
  files:examples/demo_data/files: 2 residual(s) / 4 row(s) scanned
  jsonl: 2 residual(s) / 4 row(s) scanned
total residuals: 6
report written to examples/demo_data/wipecheck-output/report.json and examples/demo_data/wipecheck-output/report.md
$ echo $?
1
```

Now remove the planted residuals and rescan the same config:

```console
$ python examples/demo_seed.py --cleanup
cleaned up residuals in /workspace/wipecheck/examples/demo_data
$ wipecheck scan -c examples/demo.yaml
wipecheck scan: scan
  chroma:examples/demo_data/chroma_db: 0 residual(s) / 2 row(s) scanned
  files:examples/demo_data/files: 0 residual(s) / 2 row(s) scanned
  jsonl: 0 residual(s) / 2 row(s) scanned
total residuals: 0
report written to examples/demo_data/wipecheck-output/report.json and examples/demo_data/wipecheck-output/report.md
$ echo $?
0
```

Install with the `chroma` extra to run the demo:

```console
pip install -e .[chroma,dev]
```

## Config reference

```yaml
subjects:
  - alice
  - charlie

surfaces:
  - type: chroma
    path: /path/to/chroma_db
    collections:        # optional; scans all collections if omitted
      - memories
  - type: files
    root: /path/to/tree
    glob: "**/*.txt"
  - type: jsonl
    paths:
      - /path/to/log.jsonl
  - type: qdrant
    url: http://localhost:6333
    collections:
      - memories

output_dir: wipecheck-output
```

`-s/--subject TOKEN` on the CLI appends additional tokens on top of whatever
is in `subjects:`.

```console
wipecheck scan -c config.yaml [-s TOKEN ...] [-o OUTDIR] [--label L]
wipecheck --version
wipecheck --list-surfaces
```

Each scan writes `report.json` and `report.md` to `output_dir`, with the
schema:

```
{label, tokens, surfaces: [{surface, rows_total, residual_count,
 residuals: [{ref, tokens, snippet (<=100 chars), meta (values trimmed
 to <=80 chars)}]}], total_residuals}
```

## Exit codes

| Code | Meaning |
|---|---|
| 0 | clean — no residuals found |
| 1 | residuals found |
| 2 | error (bad config, bad surface, missing file, ...) |

## What wipecheck is NOT

- **Not a deletion tool.** wipecheck never deletes, modifies, or writes to
  any surface it scans. It only reads.
- **Not a DSAR platform.** It doesn't track requests, deadlines, or
  jurisdictional obligations.
- **Not a memory framework.** It doesn't manage, embed, or serve memory; it
  only verifies what's left behind after you believe you deleted something.

wipecheck is designed to support erasure-verification workflows. It is not a
compliance certification and does not claim "GDPR compliant" or equivalent —
that determination is yours to make, using whatever this tool surfaces as one
input among others.

## Limitations

- Detection is a case-insensitive substring match of subject tokens against
  document text and JSON-serialized metadata/payloads. It finds residuals
  that are **visible** in that text.
- It does **not** prove embedding-level erasure. If a vector store's
  documents and metadata are scrubbed but the embedding vectors themselves
  were derived from the deleted content, those vectors may still encode
  information about it. wipecheck cannot detect this — vector content is out
  of scope for v0.1.
- The `qdrant` surface is implemented against `qdrant-client`'s `scroll()`
  API but is currently only unit-tested against a mocked client; there is no
  integration test against a live Qdrant instance in this repository's CI
  (no Docker pulls available in the environment this was built in). Treat it
  as less battle-tested than the `chroma` surface until it has run against
  real Qdrant.
- No cryptography is used anywhere in this tool. It does not sign, hash-chain,
  or notarize its reports.

## Surfaces (v0.1)

| Surface | Status |
|---|---|
| `chroma` | Primary; fully integration-tested against a real `chromadb.PersistentClient`. |
| `files` | Integration-tested. |
| `jsonl` | Integration-tested. |
| `qdrant` | Implemented; unit-tested against a mocked client only (see Limitations). |

## Development

```console
pip install -e .[chroma,dev]
pytest
ruff check .
```

## License

Apache-2.0. See [LICENSE](LICENSE).
