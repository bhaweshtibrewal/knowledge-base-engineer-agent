import json
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills" / "knowledge-base-engineer-agent" / "scripts"))
import build_index as B  # noqa: E402

DOC = "# Refunds\nRefunds are issued within ten working days of a request.\n\n## Exceptions\nCustom orders cannot be refunded.\n"


def corpus():
    d = pathlib.Path(tempfile.mkdtemp())
    (d / "policy.md").write_text(DOC)
    (d / "secrets").mkdir()
    (d / "secrets" / "notes.md").write_text("# do not index\n")
    (d / "api-token.md").write_text("# nope\n")
    return d


def test_index_has_no_text_and_refuses_secret_paths():
    d = corpus()
    idx = B.build(d)
    blob = json.dumps(idx)
    assert "issued within ten working days" not in blob
    assert sorted(idx["refused"]) == ["api-token.md", "secrets/notes.md"]
    assert [c["heading"] for c in idx["chunks"]] == ["Refunds", "Exceptions"]


def test_freshness_check():
    d = corpus()
    idx = B.build(d)
    assert B.stale(d, idx) == []
    (d / "policy.md").write_text(DOC + "\nNew line.\n")
    assert B.stale(d, idx) == ["policy.md"]
    (d / "new.md").write_text("# New\n")
    assert "new.md" in B.stale(d, idx)


def test_search_reads_text_from_source_with_lines():
    d = corpus()
    idx = B.build(d)
    hits = B.search(d, idx, "custom orders refunded exceptions")
    assert hits[0]["path"] == "policy.md" and hits[0]["lines"][0] == 4
    assert "Custom orders" in hits[0]["text"]


def test_check_cli_exit_codes():
    d = corpus()
    out = d / "index.json"
    assert B.main([str(d), "--out", str(out)]) == 0
    assert B.main([str(d), "--check", str(out)]) == 0
    (d / "policy.md").write_text("# Changed\n")
    assert B.main([str(d), "--check", str(out)]) == 1


# Found in the script sweep of 2 January 2027. Each of these failed before v0.5.4.
def test_search_finds_a_word_that_stands_once_in_a_long_section():
    d = pathlib.Path(tempfile.mkdtemp())
    (d / "a.md").write_text("# Office\n" + " ".join(f"{w} {w}" for w in "desk chair lamp door window floor wall roof stairs garden kitchen cellar".split()) + "\nThe plumber is called Ortega.\n")
    assert [h["path"] for h in B.search(d, B.build(d), "ortega")] == ["a.md"]


def test_the_first_heading_of_a_file_with_a_byte_mark():
    d = pathlib.Path(tempfile.mkdtemp())
    (d / "a.md").write_bytes(b"\xef\xbb\xbf# Refunds\nTen days.\n")
    assert [c["heading"] for c in B.build(d)["chunks"]] == ["Refunds"]
