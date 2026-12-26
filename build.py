import html
import json
import re
import shutil
from datetime import date
from pathlib import Path

root = Path(__file__).resolve().parent
output = root / "dist"
output.mkdir(exist_ok=True)
origin = "https://founder-fixture-registry-staging.mlai.au"
template = (root / "template.html").read_text()
articles = json.loads((root / "articles.json").read_text())
items = []

def page(path, title, body, prefix, meta=""):
    destination = output / path
    destination.parent.mkdir(parents=True, exist_ok=True)
    navigation = f'<a href="{prefix}articles/">Articles</a>'
    destination.write_text(template.format(title=html.escape(title), prefix=prefix,
                                           nav=navigation, body=body, meta=meta))

def byline(author, published):
    day = date.fromisoformat(published)
    name = html.escape(author["name"])
    if author["link"]:
        name = f'<a href="{html.escape(author["link"])}">{name}</a>'
    role = f', {html.escape(author["role"])}' if author["role"] else ""
    bio = f'<br>{html.escape(author["bio"])}' if author["bio"] else ""
    portrait = ""
    if author["picture"]:
        portrait = f'<img src="{html.escape(author["picture"])}" alt="" width="48" height="48">'
    return (f'<div class="byline">{portrait}<div>By {name}{role} · '
            f'<time datetime="{day}">{day.day} {day:%B %Y}</time>{bio}</div></div>')

def article_content(article):
    if "html" not in article:
        return f'<p>{html.escape(article["body"])}</p>', ""

    content = byline(article["author"], article["date"])
    description = html.escape(article["description"])
    meta = (f'<meta name="description" content="{description}">'
            f'<meta property="og:title" content="{html.escape(article["title"])}">'
            f'<meta property="og:description" content="{description}">')
    if image := article.get("image"):
        url = html.escape(image["url"])
        alt = html.escape(image["alt"])
        meta += (f'<meta property="og:image" content="{origin}{url}">'
                 f'<meta property="og:image:alt" content="{alt}">')
        content += (f'<figure><img src="{url}" alt="{alt}" '
                    f'width="{image["width"]}" height="{image["height"]}">')
        if image["caption"]:
            content += f'<figcaption>{html.escape(image["caption"])}</figcaption>'
        content += '</figure>'
    return content + article["html"], meta

for article in articles:
    slug, title = article["slug"], article["title"]
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise ValueError("Invalid article slug")
    content, meta = article_content(article)
    page(f"articles/{slug}/index.html", article.get("seo_title", title),
         f"<article><h1>{html.escape(title)}</h1>{content}</article>", "../../", meta)
    items.append(f'<li><a href="{slug}/">{html.escape(title)}</a></li>')

page("index.html", "Paperbark Workshop", (root / "home.html").read_text(), "./")
page("articles/index.html", "Articles", f"<h1>Articles</h1><ul>{''.join(items)}</ul>", "../")
for asset in ("style.css", "robots.txt"):
    shutil.copyfile(root / asset, output / asset)
if (root / "assets").is_dir():
    shutil.copytree(root / "assets", output / "assets", dirs_exist_ok=True)
