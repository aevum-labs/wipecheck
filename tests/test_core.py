from wipecheck.core import build_snippet, build_text_blob, match_tokens, trim_meta


def test_match_tokens_case_insensitive():
    assert match_tokens(["Alice"], "a note about alice's order") == ["Alice"]


def test_match_tokens_no_hit():
    assert match_tokens(["bob"], "a note about alice's order") == []


def test_match_tokens_metadata_only_hit():
    blob = build_text_blob("a generic note", {"user": "charlie"})
    assert match_tokens(["charlie"], blob) == ["charlie"]


def test_match_tokens_returns_all_matches():
    blob = build_text_blob("alice and charlie both called", {})
    assert match_tokens(["alice", "charlie", "dana"], blob) == ["alice", "charlie"]


def test_build_snippet_respects_limit():
    blob = "x" * 500 + "alice" + "y" * 500
    snippet = build_snippet(blob, ["alice"], limit=100)
    assert len(snippet) <= 100
    assert "alice" in snippet.lower()


def test_build_snippet_no_match_falls_back_to_prefix():
    blob = "no tokens here " * 20
    snippet = build_snippet(blob, ["missing"], limit=50)
    assert snippet == blob[:50]


def test_trim_meta_trims_long_string_values():
    meta = {"note": "a" * 200, "count": 3}
    trimmed = trim_meta(meta, limit=80)
    assert len(trimmed["note"]) == 80
    assert trimmed["count"] == 3


def test_trim_meta_leaves_short_values_untouched():
    meta = {"user": "alice"}
    assert trim_meta(meta, limit=80) == {"user": "alice"}
