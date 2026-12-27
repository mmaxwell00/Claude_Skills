# Claude Skills

Welcome! This is a shared collection of skills for Claude.

A skill is like a recipe card. Claude already knows how to cook, and the card tells it how to make one dish well, the same way every time. Pick the cards you want and leave the rest.

## Available skills

| Skill | What it does | Download |
|---|---|---|
| [youtube-to-skill](skills/youtube-to-skill/SKILL.md) | Turns a YouTube video, or several on one topic, into a new Claude skill, with claims checked and your approval before anything is saved | [Download](https://github.com/mmaxwell00/Claude_Skills/raw/main/downloads/youtube-to-skill.skill) |

## Install a skill

### Claude app (web or desktop)

1. Download the `.skill` file from the table.
2. Upload it in the skills area of Claude's settings. Your plan or organization may limit this.
3. Start a new chat and ask for what you need.

### Claude Code

```text
/plugin marketplace add mmaxwell00/Claude_Skills
/plugin install youtube-to-skill@mark-claude-skills
```

Or copy the skill's folder from `skills/` into `~/.claude/skills/` for all your projects, or `.claude/skills/` for one project.

## Before you install

A skill gives Claude instructions, so treat it like any other software you download. Read its `SKILL.md` first, and be careful with any skill that runs commands or connects to other services. The automatic check here catches common mistakes, but it doesn't replace your own review.

## Add a skill

1. Copy `template/` to `skills/your-skill-name/`. The folder name must match the `name` in `SKILL.md`.
2. Write the skill. Leave out passwords, keys, customer information and personal data.
3. Add a row to the table above.
4. Run `python3 scripts/skills.py build`. It checks every skill and refreshes the download files.
5. Open a pull request.
