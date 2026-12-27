# Shared Claude skills

This repo is public. Each skill lives in `skills/<name>/`.

When you add, change or remove a skill:

1. Confirm with Mark that the skill should be shared here.
2. Check for customer, employer-internal, health or personal details, and for credentials. Remove them.
3. Run `python3 scripts/skills.py build`. This updates the README table, `downloads/` and the marketplace file. Never edit those by hand.
4. If the skill needs extra setup, add a short note to the README's install section.
5. Commit the built files with the skill.
