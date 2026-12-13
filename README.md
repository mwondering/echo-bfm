# ECHO project website

Public project-page source prepared for `mwondering/echo-bfm`.
It preserves the original visual style, research figures, numerical results,
overview video, and 19 demonstration videos.

## Current status

- The local draft is `index.html`; its media URLs reference the original repository.
- The eleven authors and five affiliations are configured in the supplied order.
  `*` marks co-first authors; `†` marks corresponding authors. Each name links to a personal or faculty homepage or Google Scholar profile.
- The title preserves the original 20 shots, order, and posters. The landscape mosaic runs for 14 seconds. Portrait shows the same shots in two 14-second groups. Reduced-motion mode shows the original posters.
- The GitHub Pages workflow builds and publishes the named website from `main`.
- HTML structure, section links, gallery counts, author metadata, and desktop
  author rendering have been checked. All 43 media paths were verified against
  the pinned upstream repository tree.

## Confirm author information

Edit `site.json`. The `authors` array defines display order. Each author supports
`name`, optional `url`, `affiliations` (one-based numbers), and optional `marker`
(for example `*`). The `affiliations` array contains the corresponding institution
names. `author_notes` can explain equal contribution or correspondence.
Set `arxiv_url` to the abstract page and `paper_url` to the paper PDF. Both links are optional.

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
or downloads all 43 referenced assets from the verified upstream commit
`1b374387a5055b991cac0451d10cd95fe35c0f8d`.
It writes a self-contained website to `dist/` and enables indexing. A failed
download stops the build. Release builds require network access unless all assets
are present locally. The upstream commit is pinned so later filename changes do not break deployments.

## Publish to GitHub Pages

After the confirmed author data and files are committed to the target repository's
`main` branch, select **Settings → Pages → Build and deployment → Source → GitHub
Actions**. The included workflow builds `dist/` and deploys it on each push to `main`
or manual workflow run.

Website URL: `https://mwondering.github.io/echo-bfm/`.
Check the repository's Actions tab for the latest deployment status.

Before uploading these files, clone and inspect the existing target repository;
preserve its history and unrelated files. Do not force-push or replace its history.

Workflow setup follows the
[GitHub Pages documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).
