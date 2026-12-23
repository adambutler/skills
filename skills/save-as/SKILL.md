---
name: save-as
description: >-
  Save the current conversation for later, then list, find, resume or prune
  saved conversations. Entries live in ~/.claude-save-as.json. Use when the user
  says "/save-as save [p1|p2|p3]", "/save-as list", "/save-as find <query>",
  "/save-as resume <slug|id|description>", "/save-as prune [days|scope]", or
  "save this conversation for later".
argument-hint: "save [p1|p2|p3] | list | find <query> | resume <query> | prune [days|scope]"
---

# Save As

Arguments: `$ARGUMENTS`

Captured when this skill loaded:

- Session ID: `${CLAUDE_SESSION_ID}`
- Working directory: !`pwd`
- Time (UTC): !`date -u +%Y-%m-%dT%H:%M:%SZ`

Store: `~/.claude-save-as.json`. Helper: `python3 ${CLAUDE_SKILL_DIR}/store.py`.

## 1. Pick the mode

Take the first word of the arguments:

| First word | Mode |
|---|---|
| `save` | save (a following `p1`/`p2`/`p3` is the priority) |
| `p1`, `p2`, `p3` on its own | save with that priority |
| `list` | list |
| `find` | find, rest of the arguments is the query |
| `resume` | resume, rest of the arguments is the query |
| `prune` | prune, rest of the arguments is the scope |

No arguments, or anything else: ask with AskUserQuestion (options: save, list, find, prune; mention resume in the find option's description) and stop until answered.

## 2. Schema

The file holds one JSON object. Every entry must have every key.

```json
{
  "version": 1,
  "sessions": [
    {
      "session_id": "string - Claude Code session UUID, used by `claude --resume`",
      "emoji": "string - one emoji that fits the conversation's subject, e.g. 🔐 for auth, 🧾 for billing, 🗺️ for planning",
      "slug": "string - kebab-case, 3-7 words, also the conversation's name",
      "title": "string - one sentence summarising the conversation",
      "description": "string - detailed description: goal, what was done, decisions, current state, open questions, next steps",
      "tags": ["string - lowercase subject areas, 3-7 of them"],
      "priority": "\"p1\" | \"p2\" | \"p3\" | null",
      "last_user_message": "string - the user's last message before /save-as, verbatim",
      "last_assistant_response": "string - your last response before /save-as, verbatim",
      "cwd": "string - absolute working directory",
      "agent": "string | null - agent the session runs as (`claude --agent <name>`), null if none",
      "saved_at": "string - ISO 8601 UTC, e.g. 2026-12-23T14:05:00Z"
    }
  ]
}
```

Only `store.py` writes the file: it validates the entry, replaces an existing entry with the same `session_id` (re-saving updates, never duplicates) and keeps the list newest first.

Whenever a priority is shown (list, find, resume, prune, the save confirmation), render it with its emoji: 🔴 P1, 🟠 P2, 🟢 P3. No priority shows as `-`.

## 3. Modes

### Save

1. Write the slug, title, description and tags in the style below, and pick one emoji for the subject. Prefer a specific emoji over a generic one (💬, 📝), and avoid the priority dots 🔴🟠🟢.
2. `last_user_message` is the message the user sent just before invoking `/save-as`; `last_assistant_response` is your reply to it. Copy both verbatim, not summarised. If `/save-as` is the first message, use an empty string.
3. If the session ID above is not a UUID (the substitution failed), stop and tell the user rather than guess.
4. Find the agent. Sessions started with `claude --agent <name>` record it in their transcript:

   ```bash
   grep -h '^{"type":"agent-setting"' ~/.claude/projects/*/<session_id>.jsonl | tail -1
   ```

   Use that line's `agentSetting` as `agent`. No output means no agent: use `null`.
5. Write the entry with the Write tool to `$TMPDIR/save-as-entry.json`, then run `python3 ${CLAUDE_SKILL_DIR}/store.py upsert <that file>`. It writes to the home directory, so it needs the sandbox off: run it with `dangerouslyDisableSandbox: true`.
6. A skill can't run built-in commands, so finish with the rename for the user to paste:

   ```
   /rename <slug>
   ```

   Then show the emoji, slug, title, tags, priority and agent (if any) that were saved, in two or three lines.

#### Slug and tag style

Plain, readable, specific. Lead with the subject, then the action or angle. Tags are broad subject areas; start with the project or company name (e.g. `circle`) for work on it. Examples:

| Slug | Tags |
|---|---|
| `circle-platform-planning` | circle, planning, platform, research |
| `api-keys-remove-token-replace-with-digest` | circle, api, keys, token, digest |
| `brainstorming-vibe-coded-app-solutions` | circle, planning, ai, vibe coding, apps, research |
| `future-of-connect-handover-to-discover` | circle, planning, future, handover, discover, connect |
| `zapier-api-vs-regular-api-understanding` | circle, zapier, api, keys, research |
| `billable-contacts-review-pr` | circle, billing, review |
| `support-request-connect-accessibility` | circle, connect, support, accessibility |

Reuse tags that already exist in the store when they fit, so the vocabulary stays small.

### List

Read `~/.claude-save-as.json` (missing file: say nothing is saved yet). Show entries newest first, each as:

```
<emoji> **<slug>** · <priority as 🔴 P1 / 🟠 P2 / 🟢 P3, or "-"> · <saved_at as a short local date> · `<session_id>`
<title>
Agent: <agent>   (omit this line when agent is null)
Tags: <tags>
```

Show the full entry (description, last messages, cwd) only when the user asks about a specific one.

### Find

Read the store and match the query against slug, title, description, tags and the captured messages. Match on meaning, not only exact words. Show the best matches (up to 5) in the list format, best first, and say how confident the top match is. If one clearly wins, offer to give the resume command.

### Resume

Find the entry as in Find; if more than one fits, ask which. A running conversation can't switch to another, so give the command to run in a new terminal:

```
cd '<cwd>' && claude --resume <session_id>
```

If the entry has an `agent`, append `--agent <agent>` so the session comes back as that agent.

Then add the title and a two-line recap of the description so the user knows where they left off.

### Prune

1. Work out which entries to remove:
   - No scope: older than 30 days, via `store.py older-than 30`.
   - A number (`7`, `14d`): older than that many days, via `store.py older-than <n>`.
   - Anything else (`p3`, `tag:zapier`, `everything about connect`): read the store and pick the matching entries.
2. Show what will be removed in the list format and ask the user to confirm. Nothing matched: say so and stop.
3. After they confirm, run `store.py remove <session_id> ...` with the sandbox off, and report how many were removed.
