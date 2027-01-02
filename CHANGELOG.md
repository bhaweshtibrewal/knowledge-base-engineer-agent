# Changelog

All notable changes to Knowledge Base Engineer Agent are listed here. Versions follow semantic versioning.

## v0.5.4

- Fixed: `serve.py` showed lines such as `OPENAI_API_KEY=...`, `DB_PASSWORD=...` and a password after a bold label. They are hidden now. So are more
  kinds of keys: OpenRouter, older OpenAI, GitHub, Google and GitLab.
- Fixed: a search in a folder that does not exist answered that the notes do not cover the question. It says now that there is no such folder.
- Fixed: a long note was cut without a word. The answer says so now and names the number of lines.
- Fixed: words with accents, in other alphabets and numbers such as 2027 were not found.
- Fixed: `build_index.py --search` found only the 12 most used words of a section.
- Fixed: the first heading of a file saved with a byte mark was lost.

## v0.5.3

- The public text no longer names specific AI tools: it says any AI assistant or agent.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.5.2

- The page has a new title: "Knowledge Base Engineer: one memory for all your AI tools". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.5.1

- Fixed: the tool `version` of the server ran `git log` in the notes folder. A folder that came with its own `.git/config` could start a program on your computer that way. The git call no longer starts anything that config names. A plain `git clone` does not bring such a config, a zip or a copied folder can.
- Fixed: a heading that looks like a key or a password was sent in the line above the text. It is hidden now.
- Fixed: of a private key only the first line was hidden. All lines from BEGIN to END are hidden now, and the rest of the note when END is missing.
- Fixed: a dead link or a folder with a name that ends in `.md` stopped the server and the index.
- Fixed: `build_index.py --out` read a linked `.md` file that lies outside the folder and put its most used words in the index. It leaves such links out and says how many. If your index was made from a folder with such links, build it again.

## v0.5.0

- New: `scripts/serve.py` is a working read-only MCP server over a folder of Markdown notes, with `--try` to see an answer before
  you connect anything and `--setup` for the lines your clients need. Until now this agent only described such a server.
- It speaks MCP 2026-07-28 and the earlier versions, runs on your machine and opens no port. Tests talk to it over a real pipe.
- Fixed: `build_index.py --out` on a folder that does not exist wrote an empty index over the old one and ended as fine. It is an
  error now and nothing is written. It also refuses to write over a file that is not an index.
- Fixed: `--search` crashed when a file was deleted after the index was built. It says "the index is stale: rebuild it".
- Fixed: `--search` without a match printed nothing. It says how many sections it searched.
- Fixed: a `# comment` inside a code block was taken for a heading. Rebuild your index once after the update.

## v0.4.0

- The worked example is corrected: what it says now follows from its own numbers and sources.
- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.3.0

- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.1

- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- `examples/`: the input files of the runs in the README, so you can repeat them.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `knowledge-base-engineer-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
