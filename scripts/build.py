"""Build a dependency-free project page; release bundles the original media."""
import argparse
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import sys
from urllib.parse import urlparse
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
SOURCE = 'https://raw.githubusercontent.com/echo-bfm/echoweb/1b374387a5055b991cac0451d10cd95fe35c0f8d/'


def safe_url(value):
    if urlparse(value).scheme not in ('https', 'http'):
        raise ValueError('Links must use https:// or http://')
    return escape(value, quote=True)


def author_markup(config):
    authors = []
    affiliations = config['affiliations']
    for author in config['authors']:
        name = escape(author['name'].strip())
        if not name:
            raise ValueError('Author names cannot be empty')
        if author.get('url'):
            name = f'<a href="{safe_url(author["url"])}">{name}</a>'
        refs = author.get('affiliations', [])
        if any(type(n) is not int or not 1 <= n <= len(affiliations) for n in refs):
            raise ValueError('Author affiliation numbers must match the affiliation list')
        marks = ','.join(map(str, refs)) + escape(author.get('marker', ''))
        authors.append('<span class="author">' + name + (f'<sup>{marks}</sup>' if marks else '') + '</span>')
    if not authors:
        return '<!-- Author names and affiliations are awaiting confirmation. -->'
    result = '<p class="authors">' + ' &nbsp;·&nbsp; '.join(authors) + '</p>'
    if affiliations:
        result += '<p class="affiliations">' + '<br>'.join(
            f'<sup>{i}</sup> {escape(name)}' for i, name in enumerate(affiliations, 1)
        ) + '</p>'
    if config.get('author_notes'):
        result += '<p class="author-notes">' + escape(config['author_notes']) + '</p>'
    return result


class PageCheck(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links, self.media = set(), [], []
        self.videos = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            if attrs['id'] in self.ids:
                raise ValueError('Duplicate HTML id: ' + attrs['id'])
            self.ids.add(attrs['id'])
        if tag == 'a' and attrs.get('href', '').startswith('#'):
            self.links.append(attrs['href'][1:])
        if tag == 'img' and not attrs.get('alt'):
            raise ValueError('Image is missing alternative text')
        if tag == 'video' and attrs.get('aria-hidden') == 'true':
            if 'controls' in attrs or not {'muted', 'loop', 'playsinline'} <= attrs.keys():
                raise ValueError('Decorative video must be muted, inline, and loop without native controls')
        elif tag == 'video':
            self.videos += 1
            if not attrs.get('aria-label') or 'controls' not in attrs:
                raise ValueError('Video is missing an accessible label or controls')
        for key in ('src', 'poster', 'data-src'):
            if key in attrs:
                self.media.append(attrs[key])


def build(release=False):
    config = json.loads((ROOT / 'site.json').read_text())
    if release and not config['authors']:
        raise ValueError('Add the confirmed author list to site.json before publishing the named version.')
    page = (ROOT / 'templates/index.html').read_text()
    page = page.replace('{{AUTHORS}}', author_markup(config))
    page = page.replace('{{ROBOTS}}', 'index, follow' if release else 'noindex, nofollow')
    arxiv = config.get('arxiv_url')
    page = page.replace('{{ARXIV}}', f'<a class="resource-arxiv" href="{safe_url(arxiv)}">arXiv</a>' if arxiv else '')
    paper = config.get('paper_url')
    page = page.replace('{{PAPER}}', f'<a class="resource-paper" href="{safe_url(paper)}">Paper</a>' if paper else '')
    if re.search(r'\{\{[A-Z_]+\}\}', page):
        raise ValueError('Unresolved template token')
    check = PageCheck()
    check.feed(page)
    if set(check.links) - check.ids:
        raise ValueError('Broken section links: ' + str(set(check.links) - check.ids))
    if check.videos != 26:
        raise ValueError('Expected overview, 19 demonstration videos, 4 context videos, and 2 interactive walkthroughs')
    output = ROOT / 'dist'
    output.mkdir(exist_ok=True)
    for asset in sorted(set(check.media)):
        if not asset.startswith(('media/', 'posters/', 'figures/', 'hero/')) or '..' in Path(asset).parts:
            raise ValueError('Unexpected media path: ' + asset)
        local = ROOT / asset
        destination = output / asset
        project_asset = asset.startswith(('hero/', 'media/context-representation/', 'media/interactive-demos/'))
        if project_asset or release:
            destination.parent.mkdir(parents=True, exist_ok=True)
            if project_asset or local.is_file():
                shutil.copyfile(local, destination)
            else:
                print('Downloading', asset, flush=True)
                temporary = destination.with_suffix(destination.suffix + '.part')
                try:
                    with urlopen(SOURCE + asset, timeout=120) as response, temporary.open('wb') as stream:
                        shutil.copyfileobj(response, stream)
                    if temporary.stat().st_size == 0:
                        raise ValueError('Empty media file: ' + asset)
                    temporary.replace(destination)
                finally:
                    temporary.unlink(missing_ok=True)
        else:
            page = page.replace('="' + asset + '"', '="' + SOURCE + asset + '"')
    (output / 'index.html').write_text(page)
    (output / '.nojekyll').touch()
    if not release:
        (ROOT / 'index.html').write_text(page)
    print(f'Validated {check.videos} videos, {len(set(check.media))} media references and {len(check.ids)} section IDs.')
    print('Built', output / 'index.html')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--release', action='store_true', help='Require authors and bundle all media for GitHub Pages')
    args = parser.parse_args()
    try:
        build(args.release)
    except (ValueError, OSError) as error:
        sys.exit(str(error))
