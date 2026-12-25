"""Build the portable static site. Run with python3 -B _source/build.py."""
from datetime import date
from html import escape as e
import argparse
from markdown_it import MarkdownIt
from pathlib import Path
from urllib.parse import quote
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]

parser = argparse.ArgumentParser()
parser.add_argument('--output', type=Path, default=ROOT)
args = parser.parse_args()
out = args.output.resolve()
out.mkdir(exist_ok=True, parents=True)
if out != ROOT:
    shutil.copytree(ROOT/'assets', out/'assets', dirs_exist_ok=True)
name = 'Xavier Ferrés'
description = 'Notes on economics and data.'
md = MarkdownIt('commonmark', {'html': False}).enable('table')
posts = []
for path in sorted((ROOT/'_source/posts').glob('*.md'), reverse=True):
    if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}-[a-z0-9]+(?:-[a-z0-9]+)*', path.stem):
        raise ValueError(f'Expected YYYY-MM-DD-short-title.md: {path.name}')
    day = date.fromisoformat(path.stem[:10])
    title, topic, text = path.read_text().strip().split('\n',2)
    slug = path.stem[11:]
    if not title.startswith('# ') or not title[2:].strip() or not topic.strip() or not text.strip():
        raise ValueError(f'Expected a heading, topic and body in {path.name}')
    if any(p['slug']==slug for p in posts):
        raise ValueError(f'Duplicate post slug: {slug}')
    topic = topic.strip()
    html = md.render(text)
    posts.append(dict(slug=slug, title=title.removeprefix('# '), topic=topic, day=day,
                      date=day.strftime('%B ')+str(day.day)+day.strftime(', %Y'),
                      html=html))

def page(file, title, main):
    rel = '../' if '/' in file else ''
    fulltitle = name if file=='index.html' else title+' | '+name
    active = ' aria-current="page"' if file=='about.html' else ''
    script = '<script src="assets/topics.js" defer></script>' if posts and not title else ''
    (out/file).parent.mkdir(exist_ok=True, parents=True)
    (out/file).write_text(f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(fulltitle)}</title>
  <meta name="description" content="{e(title or description)}">
  <link rel="icon" href="{rel}assets/mark.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{rel}assets/site.css">
  {script}
</head>
<body>
  <header><div class="wrap">
    <a class="name" href="{rel}index.html"><img width="36" height="32" alt="" src="{rel}assets/mark.svg">{name}</a>
    <nav aria-label="Main">
      <a href="{rel}about.html"{active}>About</a>
    </nav>
  </div></header>
  <main class="wrap">
    {main}
  </main>
  <footer><div class="wrap"><span>{name}</span><a href="{rel}index.html">Home</a></div></footer>
</body>
</html>
''')

def timestamp(post):
    return f'<time datetime="{post["day"]}">{post["date"]}</time>'

options = ''.join(f'<option>{e(t)}</option>' for t in sorted({p['topic'] for p in posts}))
items = ''.join(f'''<li data-topic="{e(p['topic'])}">{timestamp(p)}
      <h2><a href="posts/{p['slug']}.html">{e(p['title'])}</a></h2></li>
    ''' for p in posts)
archive = f'''<div class="heading">
      <h1>Posts</h1>
      <div class="filter" hidden>
        <select id="topic" aria-label="Filter posts by topic"><option value="">All topics</option>{options}</select>
        <svg width="11" height="7" viewBox="0 0 11 7" aria-hidden="true"><path d="M1 1 5.5 5.5 10 1" stroke="currentColor" stroke-width="1.5" fill="none"/></svg>
      </div>
    </div>
    <span id="count" class="sr" role="status"></span>
    <ul class="archive">{items}</ul>'''
if not posts:
    archive = '''<div class="heading"><h1>Posts</h1></div>
    <p class="empty">No posts yet.</p>'''
page('index.html', '', archive)
page('about.html', 'About', f'''<article class="about">
  <h1>About {name}</h1>
  {md.render((ROOT/'_source/about.md').read_text())}
  <p><a href="index.html">← Home</a></p>
</article>''')
for i,p in enumerate(posts):
    newer = f'<a href="{posts[i-1]["slug"]}.html" rel="prev">← Newer post</a>' if i else '<span></span>'
    older = f'<a href="{posts[i+1]["slug"]}.html" rel="next">Older post →</a>' if i+1<len(posts) else '<span></span>'
    file = 'posts/'+p['slug']+'.html'
    page(file,p['title'],f'''<article>
    <h1>{e(p['title'])}</h1>
    <div class="meta">{timestamp(p)}<span>·</span><a href="../index.html?topic={quote(p['topic'], safe='')}">{e(p['topic'])}</a></div>
    {p['html']}
    </article>
    <nav class="pager" aria-label="Posts">{newer}<a href="../index.html">All posts</a>{older}</nav>''')
print(f'Built site with {len(posts)} posts')
