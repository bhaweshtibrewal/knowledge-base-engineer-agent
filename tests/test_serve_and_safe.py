"""The read-only server, spoken to over a real pipe. Also the index mistakes that must not come back."""
import contextlib
import io
import json
import os
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "knowledge-base-engineer-agent" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import build_index as B  # noqa: E402
import serve as V  # noqa: E402

M = "io.modelcontextprotocol/"
META = {M + "protocolVersion": "2026-07-28", M + "clientCapabilities": {}}


def folder(**files):
    d = pathlib.Path(tempfile.mkdtemp()) / "notes"
    d.mkdir()
    for name, text in files.items():
        p = d / name.replace("__", "/").replace("_DOT_", ".")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    return d


def cli(mod, *args):
    o, e = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(o), contextlib.redirect_stderr(e):
        code = mod.main([str(a) for a in args])
    return code, o.getvalue(), e.getvalue()


def ask(notes, method, **params):
    return V.answer(notes, {"jsonrpc": "2.0", "id": 1, "method": method, "params": params})


def tool(notes, name, **args):
    r = ask(notes, "tools/call", name=name, arguments=args)["result"]
    return r["isError"], r["content"][0]["text"]


def talk(d, *messages):
    lines = "".join((m if isinstance(m, str) else json.dumps(m)) + "\n" for m in messages)
    r = subprocess.run([sys.executable, "-I", str(SCRIPTS / "serve.py"), str(d)], input=lines, capture_output=True, text=True, timeout=20)
    return r.returncode, [json.loads(x) for x in r.stdout.splitlines()], r.stderr


def test_both_protocol_eras_over_a_real_pipe():
    d = folder(core_DOT_md="# Core\nWe sell forms.\n", a_DOT_md="# Refunds\nThirty days.\n")
    code, out, err = talk(
        d, {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"}, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, "not json", "",
        {"jsonrpc": "2.0", "id": 3, "method": "server/discover", "params": {"_meta": META}},
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "core", "_meta": META}})
    assert code == 0 and len(out) == 5 and "2 notes" in err
    assert out[0]["result"]["protocolVersion"] == "2025-06-18" and "resultType" not in out[0]["result"]
    assert [t["name"] for t in out[1]["result"]["tools"]] == ["search", "fetch", "core", "version"]
    assert all(t["annotations"]["readOnlyHint"] for t in out[1]["result"]["tools"])
    assert out[2]["error"]["code"] == -32700
    assert out[3]["result"]["supportedVersions"] == ["2026-07-28"] and out[3]["result"]["resultType"] == "complete"
    assert "We sell forms." in out[4]["result"]["content"][0]["text"]


def test_protocol_errors():
    n = V.Notes(folder(a_DOT_md="# A\nx\n"))
    assert ask(n, "tools/list", _meta={**META, M + "protocolVersion": "1900-01-01"})["error"]["code"] == -32022
    assert ask(n, "tools/list", _meta={M + "protocolVersion": "2026-07-28"})["error"]["code"] == -32602
    assert ask(n, "resources/list")["error"]["code"] == -32601
    assert ask(n, "tools/call", name="delete")["error"]["code"] == -32602
    assert V.answer(n, [1])["error"]["code"] == -32600 and V.answer(n, {"jsonrpc": "2.0", "method": "x"}) is None


def test_nothing_outside_the_folder_or_with_a_secret_name():
    d = folder(a_DOT_md="# A\nhello\n", api_token_DOT_md="# T\nhello hidden\n")
    (d.parent / "outside.md").write_text("# O\nhello outside\n")
    try:
        os.symlink(d.parent / "outside.md", d / "link.md")
    except OSError:
        pass
    n = V.Notes(d)
    for path in ("../outside.md", "/etc/passwd", "link.md", str(d.parent / "outside.md"), "a.md/../../outside.md", "api_token.md", ".env"):
        failed, text = tool(n, "fetch", path=path)
        assert failed and "hello" not in text, path
    _, text = tool(n, "search", query="hello")
    assert "a.md:1-2" in text and "outside" not in text and "hidden" not in text


def test_lines_that_look_like_a_key_are_blanked():
    d = folder(a_DOT_md="# Mail server\npass" + "word: hunter2222\nPort 25\n")
    failed, text = tool(V.Notes(d), "fetch", path="a.md")
    assert not failed and "hunter" not in text and "line hidden" in text and "Port 25" in text


def test_a_changed_note_is_served_at_once():
    d = folder(a_DOT_md="# Refunds\nFourteen days.\n")
    n = V.Notes(d)
    (d / "a.md").write_text("# Refunds\nNow it is thirty days, for everybody.\n")
    (d / "b.md").write_text("# Pauses\nSixty days.\n")
    assert "thirty" in tool(n, "search", query="refunds")[1] and "b.md" in tool(n, "search", query="pauses")[1]
    (d / "a.md").unlink()
    assert tool(n, "fetch", path="a.md")[0] and "No note matches. 1 sections" in tool(n, "search", query="refunds")[1]


def test_bad_arguments_are_answered():
    n = V.Notes(folder(a_DOT_md="# A\nx\n"))
    assert tool(n, "fetch", path="a.md", start="x")[0] and tool(n, "fetch", path="a.md", start=9)[0]
    assert tool(n, "search")[0] and tool(n, "search", query="a")[0]
    assert "no core page yet" in tool(n, "core")[1]


def test_nothing_to_serve_is_an_error():
    assert cli(V, "/no/such", "--try", "x")[0] == 2
    code, _, err = cli(V, folder(my_secret_DOT_md="x"), "--try", "x")
    assert code == 2 and "1 refused" in err


def test_example_matches_the_worked_example():
    code, out, _ = cli(V, ROOT / "examples" / "acme-notes", "--try", "refund after 30 days")
    assert code == 0 and out.strip() in (SCRIPTS.parent / "references" / "worked-example.md").read_text()


def test_setup_quotes_a_path_with_a_space():
    d = folder(a_DOT_md="x").rename(pathlib.Path(tempfile.mkdtemp()) / "my notes")
    out = cli(V, d, "--setup")[1]
    assert "my notes'" in out and json.loads(out[out.index("{"):out.rindex("}") + 1])["mcpServers"]["notes"]["args"][1].endswith("my notes")


def test_index_of_a_missing_or_empty_folder_writes_nothing():
    out = pathlib.Path(tempfile.mkdtemp()) / "i.json"
    out.write_text('{"files": {"a.md": "1"}, "chunks": []}')
    for corpus in ("/no/such", tempfile.mkdtemp()):
        code, _, err = cli(B, corpus, "--out", out)
        assert code == 2 and "Nothing was written" in err and "a.md" in out.read_text()
    assert cli(B, "/no/such", "--check", out)[0] == 2
    other = out.with_name("package.json")
    other.write_text('{"name": "x"}')
    assert cli(B, folder(a_DOT_md="x"), "--out", other)[0] == 2 and other.read_text() == '{"name": "x"}'


def test_search_on_a_stale_index_says_so():
    d, out = folder(a_DOT_md="# Alpha\nbeta\n", b_DOT_md="# Gamma\ndelta\n"), pathlib.Path(tempfile.mkdtemp()) / "i.json"
    cli(B, d, "--out", out)
    assert "no match in 2 chunks" in cli(B, d, "--search", "omega", "--index", out)[1]
    (d / "a.md").unlink()
    code, _, err = cli(B, d, "--search", "alpha", "--index", out)
    assert code == 1 and "stale (a.md): rebuild" in err
    assert cli(B, d, "--search", "alpha", "--index", d / "none.json")[0] == 2


def test_a_comment_in_a_code_block_is_not_a_heading():
    assert [c[0] for c in B.chunks("# Run\n```\n# install\nmake\n```\n## Stop\nx\n")] == ["Run", "Stop"]
