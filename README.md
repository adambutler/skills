# Skills

Agent skills I use day to day, packaged to install in Claude Code, Codex, Copilot, Cursor and other agents.

## 📦 Install

Pick one route per agent. Installing twice gives you every skill twice.

**Claude Code**

```bash
claude plugin marketplace add adambutler/skills
claude plugin install adambutler-skills@adambutler
```

**Codex**

```bash
codex plugin marketplace add adambutler/skills
codex plugin add adambutler-skills@adambutler
```

**GitHub Copilot CLI**

```bash
copilot plugin marketplace add adambutler/skills
copilot plugin install adambutler-skills@adambutler
```

**Gemini CLI**

```bash
gemini skills install https://github.com/adambutler/skills.git --path skills
```

**Anything else (Cursor, OpenCode, Windsurf, Amp...)** - via [skills.sh](https://skills.sh)

```bash
npx skills@latest add adambutler/skills            # all skills
npx skills@latest add adambutler/skills --skill=tldr  # one skill
npx skills@latest update                           # update
```

## 🧰 Skills

| Skill | What it does |
| --- | --- |
| [`address-pr-review-feedback`](skills/address-pr-review-feedback/SKILL.md) | Triages PR review comments into numbered, prioritised options, then applies only the ones you pick. |
| [`must-should-could`](skills/must-should-could/SKILL.md) | Presents a list of findings grouped as Must / Should / Could (or P1-P4), numbered so you can reply "do 1 and 3". |
| [`rebase`](skills/rebase/SKILL.md) | Rebases onto the latest base branch, resolves conflicts, force-pushes with lease and checks the PR description still matches. |
| [`save-as`](skills/save-as/SKILL.md) | Saves the current Claude Code conversation with a title, tags, emoji and priority, then lists, finds, resumes or prunes saved ones. Keeps them in `~/.claude-save-as.json`, outside the repo. Claude Code only, since it resumes with `claude --resume`. |
| [`slack-timezone`](skills/slack-timezone/SKILL.md) | Turns a time into a one-line, multi-timezone string for a Slack thread. Caches people's timezones in `~/.config/slack-timezone/people.md`, outside the repo. |
| [`break-it-down`](skills/break-it-down/SKILL.md) | A layered explanation for a context-switched engineer: plain gist first, then more depth so you can stop when you've got enough. |
| [`tldr`](skills/tldr/SKILL.md) | Re-explains the last answer as a one-line summary plus a few plain-language bullets. |
| [`tone-of-voice`](skills/tone-of-voice/SKILL.md) | My writing voice for docs and proposals: concise, plain, grounded, and free of AI-tell phrasing. |

## 🛠️ Adding a skill

1. Create `skills/<name>/SKILL.md` with `name` and `description` frontmatter.
2. Add a row to the table above.
3. Bump `version` in `.claude-plugin/plugin.json` - plugin installs only update when it changes.

To use skills from this repo locally while editing, run `scripts/link-skills.sh`. It symlinks each skill into `~/.claude/skills` and `~/.agents/skills`.
