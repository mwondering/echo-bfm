# ECHO project website

Public project-page source prepared for `mwondering/echo-bfm`, based on the
[original ECHO website](https://github.com/echo-bfm/echoweb).
It preserves the original visual style, research figures, numerical results,
overview video, and 19 demonstration videos.

## Current status

- The local draft is `index.html`; its media URLs reference the original repository.
- Author names, author order, affiliations, personal links, and the public paper URL
  have not been supplied. No identity or publication metadata has been invented.
- GitHub connectivity was verified on 2026-10-15. The target repository was empty
  when inspected. Website deployment remains pending confirmed author information.
- HTML structure, section links, gallery counts, JavaScript syntax, and workflow
  structure were checked locally. Browser startup was blocked by the environment;
  media downloads and visual rendering remain unverified.

## Confirm author information

Edit `site.json`. The `authors` array defines display order. Each author supports
`name`, optional `url`, `affiliations` (one-based numbers), and optional `marker`
(for example `*`). The `affiliations` array contains the corresponding institution
names. `author_notes` can explain equal contribution or correspondence.
`paper_url` is optional and should point to the confirmed public paper.

The preview omits an empty author block. Release builds require a nonempty author
list so the requested named page is not accidentally published without attribution.
The anonymous PDF is not relabeled as a named paper.

## Preview and build

Python 3.10+ is sufficient; there are no third-party dependencies.

```sh
python scripts/build.py
python -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Open `http://localhost:8000`. Preview builds use external media URLs and carry
`noindex, nofollow`. Edit `templates/index.html` rather than generated `index.html`.

```sh
python scripts/build.py --release
```

A release build copies local `media/`, `posters/`, and `figures/` files when available,
or downloads all 43 referenced assets from the original repository's `main` branch.
It writes a self-contained website to `dist/` and enables indexing. A failed
download stops the build. Release builds require network access unless all assets
are present locally. Upstream assets can change; vendor them into this repository
to retain a fixed copy.

## Publish to GitHub Pages

After the confirmed author data and files are committed to the target repository's
`main` branch, select **Settings → Pages → Build and deployment → Source → GitHub
Actions**. The included workflow builds `dist/` and deploys it on each push to `main`
or manual workflow run.

Expected URL after a successful deployment: `https://mwondering.github.io/echo-bfm/`.
This URL has not yet been deployed or verified.

Before uploading these files, clone and inspect the existing target repository;
preserve its history and unrelated files. Do not force-push or replace its history.

Workflow setup follows the
[GitHub Pages documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).
