---
name: slack-timezone
description: >-
  Format a time as a one-line, multi-timezone string for pasting into Slack,
  covering everyone in a given Slack thread (plus or minus people the user names),
  e.g. "🇬🇧 3:30pm / 🇪🇬 5:30pm / 🇮🇳 9pm / :bridge_at_night: 7:30am / :statue_of_liberty: 10:30am".
  Use when the user says "/slack-timezone", "timezone line for this thread", or
  "what's 15:30 for everyone in this thread".
---

# Slack timezone line

Needs a Slack MCP server (`slack_read_thread`, `slack_read_user_profile`, `slack_search_users`, `slack_search_emojis`).

## People file

People's timezones are cached in a local file, never in this skill:

`${XDG_CONFIG_HOME:-~/.config}/slack-timezone/people.md`

Read it at the start of every run. If it doesn't exist, create it from this template:

```markdown
# Slack timezone people

## Known people

| Name | Slack ID | Timezone | Label |
|---|---|---|---|

## Label overrides

| Zone | Label |
|---|---|
```

- **Known people** - one row per person. Mark the user's own row with `(me)` after their name.
- **Label overrides** - optional. Replaces a default label from **Labels** below, e.g. a workspace's custom emoji (`America/Los_Angeles` → `:san-francisco:`).

## Input

- **Time** - in the user's local timezone (the machine's, `readlink /etc/localtime`). Date is today unless given; it matters for DST.
- **Slack thread link** - optional.
- **Add / remove** - people to include or exclude (e.g. "+ Sam", "- Alex", "without Jo").

## Steps

1. **People** - read the thread with `slack_read_thread` (default `detailed` format, so authors come with user IDs). Collect message authors and anyone @-mentioned. Ignore bots and user groups. Apply the user's additions (resolve names via `slack_search_users`) and removals. Always include the user - their `(me)` row, or look them up with `slack_read_user_profile` without a user ID.
2. **Timezones** - use the people file for anyone listed. For everyone else, `slack_read_user_profile` (default `detailed` format; `concise` omits the timezone) and use their `Timezone`. If a profile has no timezone, say so after the line rather than guessing.
3. **Convert** - one call, DST-correct:

   ```bash
   python3 -c 'import sys; from datetime import datetime; from zoneinfo import ZoneInfo as Z
   src, when, *zones = sys.argv[1:]; t = datetime.fromisoformat(when).replace(tzinfo=Z(src))
   for z in zones: l = t.astimezone(Z(z)); print(z, l.strftime("%-I:%M%p").lower().replace(":00", ""), (l.date() - t.date()).days)' \
     Europe/London 2026-11-20T15:30 Africa/Cairo Asia/Kolkata America/Los_Angeles
   ```

4. **Dedupe** - one entry per distinct label. If two different labels land on the same local time (e.g. 🇪🇬 and 🇿🇦), keep both.
5. **Order** - the user's zone first, then the rest by local time going east from theirs, wrapping round (later-than-user ascending, then earlier-than-user ascending). E.g. 3:30pm, 5:30pm, 9pm, 7:30am, 10:30am.
6. **Learn** - add anyone newly looked up to the people file (keep it sorted by name). If a known person's Slack timezone turns out different, update their row.

## Labels

A **Label overrides** row in the people file wins over these defaults.

- Country with one primary timezone → its flag as a unicode emoji (🇬🇧, 🇪🇬, 🇮🇳, 🇵🇹, 🇧🇷, 🇲🇽, 🇨🇱...).
- Multi-timezone countries → an emoji for the zone:

  | Zone | Label |
  |---|---|
  | US/Canada Pacific | `:bridge_at_night:` |
  | US/Canada Mountain | `:mountain:` |
  | US/Canada Central | `:cityscape:` |
  | US/Canada Eastern | `:statue_of_liberty:` |
  | Australia East (Sydney/Melbourne) | `:koala:` |
  | Australia West (Perth) | `:kangaroo:` |

  For any other multi-zone case, pick a recognisable landmark/symbol emoji for that region. Check any custom emoji exists with `slack_search_emojis`, and save the choice as a label override.

## Format

- `<label> <time>` joined by ` / `. 12-hour, lowercase am/pm, no space, no leading zero, drop `:00` on the hour (`4pm`, `8:30am`, `12pm`).
- Different calendar day from the user's → append `(+1)` / `(-1)`, e.g. `:koala: 2:30am (+1)`.

## Output

1. The line, in a code block so `/copy` works.
2. Who's where, for the user only (not for Slack) - one bullet per label in the same order as the line, people's full names comma-separated:

   ```
   - 🇬🇧 Sam Smith
   - :bridge_at_night: Alex Jones, Jo Lee
   ```

Nothing else, unless a person's timezone was missing (one short line after).
