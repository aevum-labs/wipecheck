#!/usr/bin/env python3
"""Synthetic demo data seeder for the wipecheck quickstart.

Builds a small chroma directory, a files tree, and a jsonl log file under
examples/demo_data/, with planted residuals for the synthetic subject
tokens "alice" and "charlie" alongside unrelated "clean" records for
"bob" and "dana". Run with --cleanup to remove the planted residual rows
in place (surfaces stay present but clean), so the same demo.yaml config
can be scanned twice to show both exit codes.

All names and data here are synthetic personas invented for this demo.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

DEMO_DIR = Path(__file__).parent / "demo_data"
CHROMA_DIR = DEMO_DIR / "chroma_db"
FILES_DIR = DEMO_DIR / "files"
JSONL_PATH = DEMO_DIR / "logs.jsonl"

COLLECTION_NAME = "demo_memories"

RESIDUAL_DOCS = [
    ("res-1", "note about charlie's preferences", {"user": "charlie"}),
    ("res-2", "alice asked about her order status", {"user": "alice"}),
]
CLEAN_DOCS = [
    ("clean-1", "note about dana's preferences", {"user": "dana"}),
    ("clean-2", "bob asked about his order status", {"user": "bob"}),
]

RESIDUAL_FILES = {
    "notes/charlie.txt": "Follow-up notes for charlie regarding account closure.",
    "notes/alice_ticket.txt": "alice reported a billing issue last week.",
}
CLEAN_FILES = {
    "notes/dana.txt": "Follow-up notes for dana regarding account closure.",
    "notes/bob_ticket.txt": "bob reported a billing issue last week.",
}

RESIDUAL_LOG_LINES = [
    {"event": "profile_update", "actor": "charlie", "detail": "changed email"},
    {"event": "support_ticket", "actor": "alice", "detail": "refund requested"},
]
CLEAN_LOG_LINES = [
    {"event": "profile_update", "actor": "dana", "detail": "changed email"},
    {"event": "support_ticket", "actor": "bob", "detail": "refund requested"},
]


def seed_chroma() -> None:
    import chromadb

    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = client.get_or_create_collection(COLLECTION_NAME)
    all_docs = RESIDUAL_DOCS + CLEAN_DOCS
    collection.upsert(
        ids=[d[0] for d in all_docs],
        documents=[d[1] for d in all_docs],
        metadatas=[d[2] for d in all_docs],
    )


def seed_files() -> None:
    for rel, content in {**RESIDUAL_FILES, **CLEAN_FILES}.items():
        path = FILES_DIR / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)


def seed_jsonl() -> None:
    JSONL_PATH.parent.mkdir(parents=True, exist_ok=True)
    with JSONL_PATH.open("w") as f:
        for line in RESIDUAL_LOG_LINES + CLEAN_LOG_LINES:
            f.write(json.dumps(line) + "\n")


def cleanup_chroma() -> None:
    import chromadb

    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = client.get_or_create_collection(COLLECTION_NAME)
    collection.delete(ids=[d[0] for d in RESIDUAL_DOCS])


def cleanup_files() -> None:
    for rel in RESIDUAL_FILES:
        path = FILES_DIR / rel
        if path.exists():
            path.unlink()


def cleanup_jsonl() -> None:
    with JSONL_PATH.open("w") as f:
        for line in CLEAN_LOG_LINES:
            f.write(json.dumps(line) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cleanup",
        action="store_true",
        help="remove planted residual rows, leaving the rest of the demo data in place",
    )
    args = parser.parse_args()

    if args.cleanup:
        cleanup_chroma()
        cleanup_files()
        cleanup_jsonl()
        print(f"cleaned up residuals in {DEMO_DIR}")
        return

    DEMO_DIR.mkdir(parents=True, exist_ok=True)
    seed_chroma()
    seed_files()
    seed_jsonl()
    print(f"seeded demo data in {DEMO_DIR}")


if __name__ == "__main__":
    main()
