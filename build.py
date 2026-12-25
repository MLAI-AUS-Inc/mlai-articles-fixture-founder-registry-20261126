import html
import json
import re
import shutil
from datetime import date
from pathlib import Path
from urllib.parse import urljoin

root = Path(__file__).resolve().parent
output = root / "dist"
output.mkdir(exist_ok=True)
template = (root / "template.html").read_text()
articles = json.loads((root / "articles.json").read_text())
items = []
site_url = "https://founder-registry-fixture.mlai.org.au/"


def page(path, title, body, prefix, metadata=""):
    destination = output / path
    destination.parent.mkdir(parents=True, exist_ok=True)
    navigation = f'<a href="{prefix}articles/">Articles</a>'
    destination.write_text(template.format(title=html.escape(title), prefix=prefix,
                                           nav=navigation, body=body, metadata=metadata))


def day(value):
    on = date.fromisoformat(value)
    return f'<time datetime="{on.isoformat()}">{on.day} {on:%B %Y}</time>'


def byline(author):
    name = html.escape(author["name"])
    if author.get("link"):
        name = f'<a href="{html.escape(author["link"])}">{name}</a>'
    if author.get("role"):
        name += ", " + html.escape(author["role"])
    portrait = ""
    if author.get("picture"):
        portrait = f'<img src="{html.escape(author["picture"])}" alt="" width="48" height="48">'
    return f'<p class="byline">{portrait}<span>By {name}</span></p>'


def guide(article):
    folder = f'articles/{article["slug"]}'
    if (root / folder).is_dir():
        shutil.copytree(root / folder, output / folder, dirs_exist_ok=True)

    title = article.get("seo_title") or article["title"]
    description = html.escape(article["description"])
    metadata = [f'<meta name="description" content="{description}">',
                f'<meta property="og:title" content="{html.escape(title)}">',
                f'<meta property="og:description" content="{description}">',
                '<meta property="og:type" content="article">']

    author = article["author"]
    details = [day(article["date"])]
    if article.get("updated"):
        details.append("Updated " + day(article["updated"]))
    details.extend(html.escape(topic) for topic in article.get("topics", []))
    body = ['<article class="guide">', f'<h1>{html.escape(article["title"])}</h1>',
            byline(author), f'<p class="details">{" · ".join(details)}</p>']

    image = article.get("image")
    if image:
        absolute = urljoin(site_url + folder + "/", image["url"])
        metadata.append(f'<meta property="og:image" content="{html.escape(absolute)}">')
        body.append(f'<figure><img src="{html.escape(image["url"])}" alt="{html.escape(image["alt"])}" '
                    f'width="{int(image["width"])}" height="{int(image["height"])}">')
        if image.get("caption"):
            body.append(f'<figcaption>{html.escape(image["caption"])}</figcaption>')
        body.append('</figure>')

    body.append(article["html"])
    if author.get("bio"):
        body.append(f'<footer>{html.escape(author["bio"])}</footer>')
    body.append('</article>')
    page(f"{folder}/index.html", title, "\n".join(body), "../../", "\n".join(metadata))


for article in articles:
    slug, title = article["slug"], article["title"]
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise ValueError("Invalid article slug")
    if "html" in article:
        guide(article)
    else:
        text = html.escape(article["body"])
        page(f"articles/{slug}/index.html", title,
             f"<article><h1>{html.escape(title)}</h1><p>{text}</p></article>", "../../")
    items.append(f'<li><a href="{slug}/">{html.escape(title)}</a></li>')

page("index.html", "Paperbark Workshop", (root / "home.html").read_text(), "./")
page("articles/index.html", "Articles", f"<h1>Articles</h1><ul>{''.join(items)}</ul>", "../")
for asset in ("style.css", "robots.txt"):
    shutil.copyfile(root / asset, output / asset)
