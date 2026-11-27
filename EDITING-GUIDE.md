# Managing your portfolio yourself

Your normal workflow is now **write in Obsidian → copy the finished note and images into the portfolio → preview → commit → push**. The included builder creates the cards and pages. GitHub Actions runs the builder and publishes the result. No AI tool or AI service is involved.

This version replaces the earlier HTML-only editing workflow. Your five existing articles are already Markdown. You do not need to convert them again.

## 1. Understand the parts

| Part | What it does |
|---|---|
| Obsidian | The editor where you write `.md` files and paste screenshots. |
| Portfolio folder on your computer | Contains the website's source files. You can open this folder as an Obsidian vault. |
| Git | Records changes to those files. A **commit** is a saved checkpoint with a description. |
| GitHub repository | Stores the copy you **push** from your computer. |
| `build.py` | Converts finished Markdown articles into web pages, builds cards, and copies the images those articles use. |
| GitHub Actions | Runs the build when you push to `main`. |
| GitHub Pages | Serves the resulting website to visitors. |

Saving a note in Obsidian changes your local file. It does not automatically send anything to GitHub. A commit is local too; **push** sends the commits to GitHub.

## 2. Where everything lives

| File or folder | What you edit here |
|---|---|
| `config.json` | Display name, portrait location, site description and optional confirmed website URL. |
| `homepage.json` | Introduction, button wording, write-ups heading, About paragraphs, interest labels, filter buttons and footer wording. |
| `content/jerry/index.md` | Jerry's article and its card information. Each machine has its own folder. |
| `content/orion/images/` | Orion screenshots, kept separate from every other box. |
| `static/assets/gerald-njoroge.jpeg` | Your original portrait. |
| `static/assets/style.css` | Colours, spacing, typography, cards, responsive layout and circular portrait framing. |
| `static/assets/app.js` | Search, filtering, copying code and image enlargement. Usually leave this alone. |
| `templates/base.html` | Shared navigation, logo, page metadata and footer layout. |
| `templates/home.html` | Homepage section order and layout. |
| `templates/card.html` | The structure of every walkthrough card. |
| `templates/article.html` | Article header, reading area and table of contents. |
| `projects.json` | Your project entries. Empty by default, so the Projects section and navigation link are hidden. |
| `examples/walkthrough-template.md` | Starter note to copy for a new machine. Never published directly. |
| `.github/workflows/pages.yml` | Instructions GitHub follows to build and publish. |
| `site/` | Generated website. **Do not edit here:** the next build replaces it. |
| `legacy/` | Original Medium HTML, kept for comparison. Not needed for publishing; excluded by `.gitignore`. |

HTML controls structure, CSS controls appearance, and JavaScript controls interactions. Markdown and JSON hold your writing and settings. You do not need to change the layout files just to add a new article.

## 3. One-time setup on your computer

The download contains a folder named `portfolio`. Work inside that folder while testing locally.

Install Python 3.12 or newer and Git if they are not installed. Commands below run in a terminal opened in that folder. On Windows you can use PowerShell; on Kali use your terminal.

| Task | Windows PowerShell | Kali/Linux |
|---|---|---|
| Create a private Python environment for this project | `py -m venv .venv` | `python3 -m venv .venv` |
| Install the builder's libraries | `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` | `.venv/bin/python -m pip install -r requirements.txt` |
| Build the site | `.\.venv\Scripts\python.exe build.py` | `.venv/bin/python build.py` |
| Check files and article formatting | `.\.venv\Scripts\python.exe validate.py` | `.venv/bin/python validate.py` |
| Preview it | `.\.venv\Scripts\python.exe -m http.server 8000 --directory site` | `.venv/bin/python -m http.server 8000 --directory site` |

Open **http://localhost:8000** in your browser. Press **Ctrl+C** in the terminal when you want to stop the preview server. If you rebuild while the server runs in another terminal, refresh the browser to see changes. Nothing you do here changes the live website.

If Kali reports that `venv` is unavailable, install `python3-venv` through the system package manager and repeat the first step. Do not use `sudo pip`.

## 4. Connect the source files to your existing portfolio repository

The exact repository URL still needs to be confirmed. Do not use the Cytek Solar repository. Your screenshot's page title is not enough to identify the repository.

1. Open the portfolio repository on GitHub. Click **Code → HTTPS**, then copy its URL.
2. In a terminal in the folder where you keep projects, run:

   ```bash
   git clone YOUR_COPIED_REPOSITORY_URL
   ```

   Replace `YOUR_COPIED_REPOSITORY_URL`; do not type it literally. `clone` downloads the repository and remembers where future pushes go.

3. Open the newly cloned folder. Check the connection:

   ```bash
   git remote -v
   git status
   ```

   `remote -v` shows the repository address. It must be your portfolio. `status` shows the branch and changed files.

4. Copy these items from the downloaded `portfolio` folder into the **top level** of the cloned repository:

   - `build.py`, `validate.py`, `requirements.txt`
   - `config.json`, `homepage.json`, `projects.json`
   - `content/`, `static/`, `templates/`, `examples/`, `tests/`
   - `.github/`, `.gitignore`
   - `README.md`, `EDITING-GUIDE.md`, `IMAGE-RECOVERY.md`

   Do not place them inside a second `portfolio/` folder. Do not copy `site/`, `.venv/`, your complete Obsidian vault, original archive files, or exploit payloads. Keep the repository's existing `.git` folder—it contains its Git connection and history. If a `.github` directory already exists, inspect its workflows and avoid leaving two workflows that both deploy the site.

5. Edit `config.json` to confirm your displayed name and add the real `repository_url`. You may leave `site_url` blank: the supplied Actions workflow obtains the actual Pages URL automatically. The script never guesses a username or touches Vercel.
6. In GitHub repository **Settings → Pages → Build and deployment**, choose **GitHub Actions** as the source. This is different from the earlier “Deploy from a branch” setting.
7. In the cloned folder, record and upload the new source files:

   ```bash
   git status
   git add build.py validate.py requirements.txt config.json homepage.json projects.json content static templates examples tests .github .gitignore README.md EDITING-GUIDE.md IMAGE-RECOVERY.md
   git diff --cached --stat
   git commit -m "Set up Markdown portfolio publishing"
   git push origin main
   ```

   - `git add` selects files for the next checkpoint.
   - `git diff --cached --stat` lists what that checkpoint will contain.
   - `git commit -m` creates the checkpoint with your message.
   - `git push origin main` sends the commits to the remote repository's `main` branch.

   These instructions assume your repository's branch is `main`, matching `pages.yml`. If it is different, adjust both deliberately. Git may ask you to sign in through your credential manager. Use the portfolio account.

8. Open **Actions** in the repository. Select **Build and publish portfolio**. When it succeeds, use the Pages link under **Settings → Pages**. If it fails, open the failed step and read the error; a missing screenshot or invalid property is now reported clearly.

The workflow deploys **only `site/`**, not the whole repository. GitHub still exposes tracked source files in a public repository, so keeping something out of the built website does not make it private.

## 5. Add your next walkthrough from Obsidian

Suppose the new box is called `example-box`.

1. Finish the walkthrough in your normal Obsidian vault. Keep active-machine notes and unfinished private work there.
2. Confirm that publication is permitted. For an HTB machine, check its current **retired** status. “Expired” is not the same as retired.
3. In the portfolio source folder, create `content/example-box/` and an `images/` folder inside it.
4. Copy `examples/walkthrough-template.md` to `content/example-box/index.md`.
5. Copy your finished writing into this note below its properties. Copy **only the screenshots used by this box** into its `images/` folder.
6. Open the portfolio folder as a separate vault in Obsidian if you want to edit it there. Keeping a separate publishing vault makes it easier to see what is intended to become public.
7. Fill in the properties at the top of the note:

   ```yaml
   ---
   title: "Example Box"
   date: "2026-11-27"
   summary: "A short, specific description of the weaknesses covered in this walkthrough."
   tags: ["Web security", "Linux"]
   platform: "Hack The Box"
   os: "Linux"
   status: "retired"
   published: true
   eligibility_source: "Paste the page where you confirmed publication is permitted"
   ---
   ```

| Property | Effect on the website |
|---|---|
| `title` | Card title and article heading. |
| `date` | Displayed date and newest-first ordering. Use `YYYY-MM-DD`. |
| `summary` | Card description and article introduction. |
| `tags` | Card labels and searchable terms. Match filter spelling exactly. |
| `platform` | Platform label, such as Hack The Box. |
| `os` | Optional operating-system label. |
| `status` | `retired`, or `publication-permitted` for other content you have permission to publish. |
| `published` | Must be the boolean `true` to include the note. `false` skips it. |
| `eligibility_source` | Your record of why it can be published; the builder checks it exists but does not independently verify permission. |
| `cover` | Optional relative path to an image for the card, for example `images/machine-logo.png`. Otherwise the card uses its existing letter design. |

Use quotes around text containing colons or special characters. `true` and `false` should not be quoted. Folder names should be lowercase, using hyphens instead of spaces. The folder name becomes the URL: `content/example-box/index.md` produces `articles/example-box.html`.

The card is created automatically. **You do not edit the homepage to add a card.**

### Screenshots in Obsidian

Both formats work:

```markdown
![[images/nmap-results.png]]

![Nmap scan showing open ports](images/nmap-results.png)
```

If your old note has `![[Pasted image 20261126102502.png]]`, either copy that exact file into the article's `images/` folder or rename the file and update the reference. The builder can find a uniquely named file within the article folder. It refuses missing or ambiguous files rather than silently choosing an image from another box.

Obsidian's `|300` image-size suffix is accepted; the site's responsive styles control display size. Images open larger when clicked. Standard Markdown alt text is preferable because it describes the image for readers who cannot see it.

Configure Obsidian's attachment location to keep each note's screenshots together, or move them manually before publishing. A note's image link does not contain the image itself: copying the `.md` alone is insufficient. This is exactly what happened in `jerry.zip`.

Supported: headings, emphasis, lists, links, tables, fenced code and local image embeds. Obsidian plugins, note transclusions, Dataview queries, and `[[links to other notes]]` are not converted into website features. Use ordinary Markdown links when linking pages.

### Code blocks

Use three backticks, the language name, your commands, then three closing backticks:

````markdown
```bash
nmap -sV 10.129.1.10
```

```powershell
Get-ADUser -Filter *
```
````

For captured output with no particular language, use `text`. The language affects colours, not execution. The website never runs the commands in your notes.

## 6. Preview and publish a new article

Build and preview using the commands in section 3. Check the article, card, images, code blocks, links and narrow browser layout. Then from the repository folder:

```bash
git status
git add content/example-box
git diff --cached --stat
git commit -m "Add Example Box walkthrough"
git push origin main
```

After the first setup, that is the normal publishing cycle. The workflow runs, creates the new card, copies its screenshots and updates the live site. Other articles are retained from their source notes.

If a teammate or a GitHub web edit has changed the repository, run `git pull --ff-only` **before starting local edits**. If Git reports a conflict or refuses the pull, resolve the reported difference rather than force-pushing.

## 7. Change an existing article

Open, for example, `content/lame/index.md` in Obsidian. Edit the writing, card summary or tags, then rebuild and preview. Commit only that article folder:

```bash
git add content/lame
git commit -m "Clarify Lame enumeration and update screenshots"
git push origin main
```

An image change needs both the image file and the changed note committed. Keep existing folder names when possible because renaming a folder changes the article URL. To remove an article from the website, change `published` to `false` and push. A fresh build removes its generated page and copied images. This does **not** erase its source or Git history from a public repository.

## 8. Edit each homepage section

### Name, page description and photo

Edit `display_name` and `description` in `config.json`. To replace your portrait, place a new photo in `static/assets/` and change `portrait`, for example `assets/my-photo.jpg`. This updates both the small navigation photo and large homepage photo. The current CSS frames your supplied photo as a circular headshot; a different photo may need a different crop.

### Introduction and About

Open `homepage.json`. Edit `intro`, `about_heading`, and the strings in `about_paragraphs`. Keep double quotes and commas valid. Each entry in `about_paragraphs` becomes a separate paragraph. `interests` controls the small labels beneath About. `eyebrow`, `button_text`, `writeups_title`, `writeups_intro`, and `footer_text` are also directly editable.

### Search and filters

Search reads the title, summary and tags automatically. To add a filter, add its exact label to `filter_tags` in `homepage.json`, and apply the same tag to relevant notes. Adding a tag to an article alone does not add a filter button; it does still make the tag searchable.

### Colours and fonts

Open `static/assets/style.css`. Near the beginning, `:root` defines `--bg` (page), `--panel` (cards), `--line` (borders), `--text`, `--muted`, and `--accent` (teal). Change the colour values there. The `body` font sets normal text; `pre` and monospace selectors control code. Maintain readable contrast.

### Card layout and spacing

The `.grid` rule controls columns. `.card`, `.card-art` and `.card-body` control the card, artwork area and text padding. Mobile rules near `@media` change the column count. To change the information order inside each card, edit `templates/card.html` once; every card uses it.

### Circular headshot

At the end of `style.css`, the comment `Circular headshot framing` marks the crop rules. `border-radius:50%` makes a circle; `overflow:hidden` hides the surrounding photo. The enlarged image and its `left`/`top` offsets position your face. Decrease the image's percentage width to zoom out; adjust `left` and `top` in small increments while previewing. The original JPEG is not modified.

### Navigation and section order

Edit `templates/base.html` for navigation. Edit `templates/home.html` to rearrange sections. Words such as `$intro` are template placeholders filled from JSON; do not delete them unless you mean to remove that content.

### Projects

`projects.json` starts as `[]`. Add a real project when ready:

```json
[
  {
    "title": "My Active Directory lab",
    "summary": "Describe what you actually built and documented.",
    "url": "https://github.com/YOUR-USERNAME/YOUR-LAB-REPOSITORY"
  }
]
```

Replace the example URL with your real project URL. Adding an entry makes the Projects section and navigation link appear. Removing all entries hides them again. No project is fabricated or prefilled.

## 9. Fix mistakes and recover an earlier version

For an unpublished local mistake, use your editor's Undo. For a published mistake, edit the source, commit the correction, and push again. GitHub retains previous commits, so you can inspect **History** for a file to compare changes. For a complete bad commit, `git revert COMMIT_ID` creates a new commit undoing it; inspect the result and push. Avoid force pushes or destructive reset commands while learning.

Common failures:

| Symptom | What to check |
|---|---|
| New card absent | File must be `content/slug/index.md`, with `published: true`. Check Actions for an error. |
| Old design still shows | Confirm Pages uses GitHub Actions and the latest run succeeded. Refresh without cache. |
| Image missing | Copy the actual image, check spelling/capitalization and its path. GitHub is case-sensitive. |
| Build fails on YAML | Check indentation, quotes and the opening/closing `---` lines. |
| Build fails on JSON | Check commas, double quotes and brackets; JSON does not allow comments. |
| Changes vanish after rebuilding | You edited generated `site/` files; edit `content/`, `static/`, JSON or templates instead. |
| Draft appears in GitHub | `published: false` affects the website, not repository visibility. Keep private drafts outside a public repository. |
| Upload worked but site did not change | Look at the Actions run; `git push` and successful deployment are separate steps. |

## 10. Current image recovery

Read `IMAGE-RECOVERY.md` for the exact file-by-file matches. Fourteen screenshots have been restored. Twenty image references remain missing: five machine logos and fifteen screenshots. None were replaced using a different machine's images.

## References

- Obsidian image embeds: https://help.obsidian.md/embeds
- GitHub Pages publishing sources: https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site
- Custom Pages workflows: https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages
- HTB publication guidelines: https://help.hackthebox.com/en/articles/5188925-streaming-writeups-walkthrough-guidelines
