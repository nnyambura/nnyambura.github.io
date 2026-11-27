# Gerald Njoroge — cybersecurity portfolio

A static portfolio built from Obsidian-compatible Markdown notes. No AI service, database or paid hosting is required.

**Start with [EDITING-GUIDE.md](EDITING-GUIDE.md).** It explains the one-time GitHub setup, adding a walkthrough, editing every homepage section, image handling, previewing, committing, pushing and undoing changes.

## Quick reference

- Write and edit articles: `content/BOX-NAME/index.md`
- Keep each box's screenshots: `content/BOX-NAME/images/`
- Edit homepage wording: `homepage.json`
- Edit your name, photo path and description: `config.json`
- Edit appearance: `static/assets/style.css`
- Edit page layout: `templates/`
- Add real projects: `projects.json`

Install Python dependencies with `python -m pip install -r requirements.txt` inside a virtual environment, then:

```bash
python build.py
python validate.py
python -m http.server 8000 --directory site
```

Open http://localhost:8000. `site/` is generated output; changes belong in the source files above. A full build removes stale pages and images before regenerating the website.

## Publishing

The source files belong at the top level of your portfolio repository. Set repository Settings → Pages → Source to **GitHub Actions**. The included `.github/workflows/pages.yml` builds and publishes only `site/` when you push to `main`. Read the guide before copying files, because this differs from the earlier branch-based setup. The actual repository address has not yet been confirmed or modified.

Only add reviewed, public-ready notes to a public repository. `published: false` skips website generation but does not make a tracked note private on GitHub.

## Included content and recovery

Five published HTB walkthroughs: Jerry, Cicada, Lame, Orion and Cap. Fourteen local screenshots restored from the supplied Obsidian archive. See [IMAGE-RECOVERY.md](IMAGE-RECOVERY.md) for exact matches and the twenty remaining missing image references. Other course files and exploit payloads were not imported.

Original article HTML is kept in `legacy/` for preservation checks and ignored by Git. It is not deployed. `assets-manifest.json` and `image-recovery.json` document recovery provenance; the Markdown notes, not those reports, now determine which images appear.

`make_preview.py` can generate a standalone `portfolio-preview.html` after a build. This is a review file, not the deployment entry point. Uploading it alone is not the publishing workflow.
