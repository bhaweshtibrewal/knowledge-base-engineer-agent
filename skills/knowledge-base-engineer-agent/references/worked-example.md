# Worked examples

## A founder with three notes

Invented: Acme Forms, one founder, Claude Code for the product and Codex for the website. One said "14 days" for a refund, the other
"30 days". The notes are in `examples/acme-notes` of the repository.

```text
$ python3 scripts/serve.py examples/acme-notes --try "refund after 30 days"
billing.md:3-6 (Refunds)
## Refunds
Full refund within 30 days, no reason needed. After 30 days no refund, but they can stop at any time.
Decided 2026-06-02. It replaces the 14 days on the old pricing page.

voice.md:3-4 (Refund mails)
## Refund mails
Say yes in the first line. Name the amount and the day it arrives. Never ask why they leave.

billing.md:7-8 (Failed cards)
## Failed cards
We try again after 3 and 7 days. After 14 days the account is paused. Nothing is deleted for 90 days.

(3 notes, 6 sections. Not served because of the name: api-token.md)
```

What happens next:

1. `--setup` prints two lines. The founder pastes one for Claude Code and one for Codex.
2. The same question in both: "How long can a clinic ask for a refund? Name the file and the lines." Both answer 30 days from
   `billing.md`, lines 3 to 6.
3. The old pricing page still says 14 days. The note says which one is right and since when, so the page gets fixed.
4. "Do you have a yearly plan?" gets the answer from `core.md`: no. "Do you work with dentists?" gets "No note matches". The founder
   writes that note next.

`api-token.md` was not served because of its name, and the run says so. If it is about design tokens, rename it.

## One shared knowledge base for a small agency

Invented company: a nine-person web agency with two AI assistants. One can connect to a server, one cannot.

### Monday: capture

- A designer pastes a long thread of 14 posts about form design. The intake script copies it exactly into
  `intake/raw/`, then splits it into 14 item files.
- Three items repeat a lesson already in `themes/forms.md` ("show errors next to the field"). Two come from the same
  author as the earlier source, so the lesson gains sources but keeps its confidence. One comes from a different
  author, so confidence moves up one level.
- One item says long forms convert better than short ones. `themes/forms.md` says the opposite. Both views now sit in
  the lesson, each with its sources, marked disputed. A claim of "40 percent more sign-ups" has no source and is
  marked unverified.
- One proposal enters the queue: try inline errors on the agency's own contact form. The owner says yes on Tuesday.

### Wednesday: serve

- `build_index.py` indexes 212 chunks. The freshness check passes in CI.
- The assistant that can connect pulls lessons from the read-only server with path and line ranges.
- The other gets a generated pack stamped with its build date and a line saying it has no live connection.

### Result

- 14 items in: 3 of them strengthened one lesson, 1 left a lesson disputed, 1 claim is unverified. 1 proposal approved.
- No outside text left the private intake folder.
