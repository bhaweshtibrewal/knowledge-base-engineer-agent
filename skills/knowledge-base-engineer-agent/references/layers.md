# Layers

| Layer | What it holds | How it reaches a tool | Freshness |
|---|---|---|---|
| Locked core | the few facts and rules that rarely change | pasted into each tool's instructions | by hand, rarely |
| Packs | voice, terms, playbooks by topic | uploaded as knowledge files where a tool takes files | by hand, per changed pack |
| Everything else | the full corpus | fetched from the server when needed | updates with each push |

## Why the layers

Some assistants cannot connect to an MCP server. Some instruction fields cannot be written by any API. Those
need pasted text. Keep the pasted part small so it rarely goes stale. Tell the model in its instructions to fetch the
current core from the server when it can.

## Tools without a connection

Their instructions must say they have no live connection. Otherwise a model asked to "check the server" may claim it
did. Stamp the pack with its build date so a reader knows its age.
