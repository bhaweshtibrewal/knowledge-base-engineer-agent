# Capture and intake

Lessons that live only inside one project are learned again in the next one. This file is the capture side: how a
lesson or a pasted source becomes a note any project can find.

## Folder shape

```text
knowledge/
  index.md              one line per place lessons live, grouped by theme
  themes/<theme>.md     the merged lessons for one theme, each with sources
  notes/<id>.md         one note per lesson
  intake/raw/           exact copies of pasted sources (private, never served outside the team)
  intake/items/         one file per item after a bulk paste is split
  proposals.md          changes waiting for an owner
```

## Keep the paste exact

- Copy the source from the raw export or transcript with a script, not by retyping. Retyping changes quotes,
  dashes and spacing. Then a quote check fails.
- Re-running the extract on the same input gives the same files.
- A bulk paste (a feed, a thread, a list of posts) is split into one file per item, in its original order, each
  with an id.

## One note per lesson

Each note holds: id, a one-line lesson, why it matters, the evidence, the source ids, a confidence level and a status
for your own work (doing it, worth trying, partly doing, in tension with a decision, watching or not for us).

## Merge into themes

1. Find the theme file the lesson belongs to. Create one only if no theme fits.
2. Same lesson already there: add the new source id. Raise confidence only if this source stands apart from the earlier ones (another
   author or school, not the same team saying it twice).
3. Opposite lesson already there: keep both views in the lesson, each with its sources. Mark it as disputed.
4. Figures without a source are marked unverified wherever they appear.

## The cross-project index

- One file lists every place lessons live across all projects, by theme, as pointers. It never copies the lessons.
- A new lesson store anywhere gets a line here the day it appears.

## The proposal queue

- A lesson that suggests a change to your own work becomes a proposal: what, where, why and the lesson id.
- Nothing in the queue is applied until its owner says yes. Record the answer and the date.

## What never leaves the team

- Outside text in `intake/raw/` and `intake/items/`.
- Names of the people who wrote it, unless the source is public and the owner agrees.
- Only rewritten lessons may be served to public tools or published.

## A wrong digest poisons everything downstream

- When many pieces are generated from one shared digest or summary, one wrong fact there spreads into all of them.
  A fix pass that runs through the same wrong digest leaves the errors in.
- Fix the digest at its source first. Then gate every generated piece CLEAN or HOLD against the sources, and publish
  only CLEAN.

## Merge means integrate

1. Show the target structure first.
2. Fold both sources into that one structure and remove duplicates.
3. Re-check each fact against its own source.
4. Write plain-word rows. Never paste the two sources side by side.
