# Skills

Agent skills I use day to day. They're plain `SKILL.md` folders, shared here as a public repo rather than a plugin marketplace - take what's useful.

## 📦 Install

**All skills, kept up to date** - clone and symlink them into `~/.claude/skills` and `~/.agents/skills`:

```bash
git clone https://github.com/adambutler/skills.git
cd skills && scripts/link-skills.sh
```

Pull to update. The symlinks mean changes show up straight away.

**One skill** - copy its folder into your agent's skills directory, e.g.:

```bash
cp -r skills/tldr ~/.claude/skills/
```

**Other agents (Cursor, OpenCode, Codex...)** - [skills.sh](https://skills.sh) installs straight from this repo:

```bash
npx skills@latest add adambutler/skills --skill=tldr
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
3. Run `scripts/link-skills.sh` to link it locally.
