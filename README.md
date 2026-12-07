# Acme Bakery: website

The website of Acme Bakery, a **fictional** bakery. This repository is a demo for [Portfull](https://github.com/its-bzak/portfull): its pull requests, issues and CI results appear, in plain English, on the bakery's [live status page](https://portfull.purplerock-1631c0cd.centralus.azurecontainerapps.io/projects/acme-bakery). The online ordering part lives in [acme-bakery-orders](https://github.com/its-bzak/acme-bakery-orders).

## The site

Plain HTML and CSS with no build step: open `index.html` in a browser.

## Checks

```bash
python -m unittest discover -s tests -v
```

The checks read every page and fail if one has no language, no title or more than one main heading, if a local link leads nowhere, if an image has no `alt` text, or if a menu item is missing its price. They need only Python's standard library. CI runs them on every push to `main` and on every pull request.
