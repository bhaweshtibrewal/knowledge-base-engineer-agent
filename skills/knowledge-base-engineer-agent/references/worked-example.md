# Worked example: one shared knowledge base for a small agency

Invented company: a nine-person web agency with two AI assistants. One can connect to a server, one cannot.

## Monday: capture

- A designer pastes a long thread of 14 posts about form design. The intake script copies it exactly into
  `intake/raw/`, then splits it into 14 item files.
- Three items repeat a lesson already in `themes/forms.md` ("show errors next to the field"). Two come from the same
  author as the earlier source, so the lesson gains sources but keeps its confidence. One comes from a different
  author, so confidence moves up one level.
- One item says long forms convert better than short ones. `themes/forms.md` says the opposite. Both views now sit in
  the lesson, each with its sources, marked disputed. A claim of "40 percent more sign-ups" has no source and is
  marked unverified.
- One proposal enters the queue: try inline errors on the agency's own contact form. The owner says yes on Tuesday.

## Wednesday: serve

- `build_index.py` indexes 212 chunks. The freshness check passes in CI.
- The assistant that can connect pulls lessons from the read-only server with path and line ranges.
- The other gets a generated pack stamped with its build date and a line saying it has no live connection.

## Result

- 14 items in: 3 of them strengthened one lesson, 1 left a lesson disputed, 1 claim is unverified. 1 proposal approved.
- No outside text left the private intake folder.
