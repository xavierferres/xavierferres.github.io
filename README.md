# Xavier Ferrés

[xavierferres.github.io](https://xavierferres.github.io/) · [RSS feed](https://xavierferres.github.io/feed.xml)

GitHub Actions builds this website from Markdown and publishes it to GitHub Pages.

## Publishing

Add a file named `YYYY-MM-DD-short-title.md` to `_source/posts/`. Use a unique short title with lowercase letters, numbers and hyphens. The date controls the order of the posts.

Put `# ` followed by the title on the first line and the topic on the second line. Leave one blank line, then write the post in Markdown. Store charts and downloads in `assets/` and link to them from the post using paths such as `../assets/chart.png`. Edit the About page in `_source/about.md`.

A push to `main` triggers a build of the site and RSS feed. All files in the repository are public. Keep drafts and confidential data outside the repository.

## Local preview

With Python 3.10 or later, run the following in a fresh checkout.

    python3 -m venv .venv
    source .venv/bin/activate
    python3 -m pip install -r requirements.txt
    python3 _source/build.py --output _site
    python3 -m http.server 8765 --bind 127.0.0.1 --directory _site

Open http://127.0.0.1:8765 and rerun the build command after edits. The default output without `--output` is the project root.
