# NCAICR website

Nepal Centre for Agricultural Innovation and Climate Resilience

Live site: https://erabhishekpandey.github.io/NCAICR/

- **`web/`** is the website itself, written in Python (Django), with an admin panel, application forms and farming tools. [`web/README.md`](web/README.md) explains how to put it on a Python host.
- **`docs/`** is a copy for GitHub Pages, made from `web/`. GitHub Pages has no server, so the copy has no admin panel, applications go by email, and the AI consultant is off.

GitHub Pages must be set to publish the `main` branch and the `/docs` folder.

Don't edit the pages in `docs/` by hand, because the next build replaces them. Change `web/core/first_content.py` (texts, team, projects, news), then run:

```bash
pip install -r web/requirements.txt
bash web/build_pages.sh
```

Commit the result to `main`, and GitHub publishes it in a few minutes.

`assets/` holds the logo, team photos and fonts. `guides/` holds the worksheets. The licences of the two typefaces are in `assets/fonts/`.
