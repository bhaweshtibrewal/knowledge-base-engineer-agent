# Server contract

`scripts/serve.py` is this contract as a program. It speaks MCP over standard input and output
(https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio, read 31 Dec 2026) and also answers the earlier
versions that start with `initialize`. All tools are read-only.

| Tool | Input | Output |
|---|---|---|
| `search` | query, optional folder and limit (10 at most) | per hit: path, line range, heading and text |
| `fetch` | path, start line, end line | the text of those lines, read from the corpus at request time |
| `core` | none | the locked core, built from the corpus |
| `version` | none | number of notes, last change, files not served and the last commit |

## Rules

- Text is read from the corpus files when asked, not from a stored copy.
- Every answer carries path and lines so a user can open the source.
- Refuse paths outside the corpus and paths on the deny list.
- Log requests without the query text if queries may hold personal data.
- Rebuild the index on every push. Serve the commit it was built from.

## Limits of the shipped server

- 400 lines or 40,000 characters per `fetch`, 3,000 characters per search hit. Claude Code warns above 10,000 tokens per tool
  result (https://code.claude.com/docs/en/mcp, read 31 Dec 2026), so ask for fewer lines when it does.
- The index is built in memory when the server starts and again when a file changes. On one laptop 2,000 files with 10,000
  sections took about 0.3 seconds to start and 0.3 seconds per search (31 Dec 2026). Larger sets were not measured.
- One person, one machine. The client starts it with that person's rights.

## What hosting it for a team adds

A server with an address on the internet needs sign-in, a list of who may connect, a log without the query text, limits per
person and somebody who updates it. This script has none of that. Do not put it behind a public address as it is.
