# hsmalley.github.io

Personal site and portfolio for Hugh Smalley — a [Hugo](https://gohugo.io)
site themed with [Blowfish](https://blowfish.page/), built by GitHub Actions
and published to GitHub Pages.

- **Content:** `content/how-to/` (guides) and `content/cv.md` (résumé)
- **Look:** velvet scheme in `assets/css/schemes/velvet.css`, everything
  else in `assets/css/custom.css` — dark-only, self-hosted fonts
- **Theme:** [Blowfish](https://github.com/nunocoracao/blowfish) as a git
  submodule in `themes/blowfish`

## Develop locally

```sh
brew install hugo
pre-commit install         # git hooks: lint/secrets/format (once per clone)
hugo server            # http://localhost:1313
pre-commit run --all-files   # full tree check
```

## Regenerate generated assets

```sh
python3 scripts/make_card.py       # social card -> static/img/social-card.png
python3 scripts/make_favicons.py   # favicon set -> static/
```
