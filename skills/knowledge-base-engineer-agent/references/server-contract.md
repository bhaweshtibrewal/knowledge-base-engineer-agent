# Server contract

All tools are read-only.

| Tool | Input | Output |
|---|---|---|
| `search` | query, optional folder | up to N hits: path, heading, line range, score |
| `fetch` | path, start line, end line | the text of those lines, read from the corpus at request time |
| `core` | none | the locked core, built from the corpus |
| `version` | none | corpus commit and index build time |

## Rules

- Text is read from the corpus files when asked, not from a stored copy.
- Every answer carries path and lines so a user can open the source.
- Refuse paths outside the corpus and paths on the deny list.
- Log requests without the query text if queries may hold personal data.
- Rebuild the index on every push. Serve the commit it was built from.
