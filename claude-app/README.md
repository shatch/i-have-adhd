# i-have-adhd for the Claude app

Fork of [ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd) that runs in the **Claude app**: Claude Desktop and claude.ai chat, Projects and Cowork. The original targets coding tools like Claude Code; this fork packages it for the app and adds an everyday edition for school, work, email, money and chores.

## Install (about 5 minutes)

1. Download **[i-have-adhd-everyday.zip](https://github.com/shatch/i-have-adhd/releases/latest/download/i-have-adhd-everyday.zip)**. Don't unzip it.
2. Turn on file creation, which skills need: open [claude.ai/settings/capabilities](https://claude.ai/settings/capabilities) and switch on **Create and edit files** (older layouts: **Code execution and file creation**).
3. Upload the skill: in the Claude Desktop sidebar, click **Plugins → Add → Upload plugin**, choose the ZIP, check that the preview shows **i-have-adhd**, and click **Upload**. (The app now lists skills and plugins together, so "Upload plugin" also takes skill ZIPs. On the web, or in older app versions, use [claude.ai/customize/skills](https://claude.ai/customize/skills) → **+ → Create skill → Upload a skill**.)
4. Make sure the skill is switched on: it appears under **Plugins → Skills**.
5. In any chat, type `/i-have-adhd` or say "ADHD mode". Claude confirms in one line.

Turn it off in that chat by saying **"stop ADHD mode"**.

## Make it always on (optional)

The skill lasts for one chat. To get the same behavior in every chat without typing anything, copy [`always-on.txt`](always-on.txt) and paste it into either:

- **Your instructions for Claude** in Settings: applies to every chat, or
- **A Project's instructions**: applies only inside that Project (good for a "Homework" or "Work" project).

Pick the skill or the always-on text. Using both does no harm but adds nothing.

## Which ZIP?

| File | For |
| --- | --- |
| `i-have-adhd-everyday.zip` | Most people. Everyday examples, no-guilt wording for missed deadlines, acknowledges overwhelm before the next step. |
| `i-have-adhd-original.zip` | The upstream rules unchanged, packaged for the app. Coding-flavored examples. |

## Feedback

Send feedback privately to whoever shared this with you, not as a public GitHub issue. Useful answers, one line each:

1. What did you ask Claude?
2. What was the first line of its answer, and could you act on it right away?
3. Anything that annoyed you, felt preachy, or was missing?
4. Did it stay in ADHD mode for the whole chat?

---

## For maintainers

- `main` mirrors upstream exactly. Never commit to it. `sync-upstream.yml` fast-forwards it daily (set the fork's default branch to `claude-app`, or the schedule won't run).
- `claude-app` holds fork changes, kept additive so rebases stay clean:
  - `claude-app/` — everyday edition, always-on text, this guide
  - `scripts/build_claude_app_zip.py` + `tests/test_build_claude_app_zip.py` — packager (stdlib only)
  - `.github/workflows/claude-app-release.yml`, `.github/workflows/sync-upstream.yml`
- Rebase after a sync: `git fetch origin && git rebase origin/main claude-app && git push --force-with-lease`.
- Release: `git tag claude-app-v0.1.0 && git push origin claude-app-v0.1.0`. Update `RELEASE_NOTES.md` first.
- Build locally: `python3 scripts/build_claude_app_zip.py --skill claude-app/everyday/i-have-adhd/SKILL.md --license LICENSE --out dist/i-have-adhd-everyday.zip`
