# Leonzon SeedGrower website

The public website of Leonzon SeedGrower, a rice seed grower in Mabini, Sto. Domingo, Nueva Ecija.
It is plain HTML, CSS and JavaScript, built to be hosted on GitHub Pages. There is no framework
and nothing to install to view it.

- **Design:** Doop canvas `OLMxzL1ABi` ("Leonzon SeedGrower - Website")
- **Plan and content questions:** [SITE-PLAN.md](SITE-PLAN.md), [CONTENT-REVIEW.md](CONTENT-REVIEW.md), [GLOSSARY.md](GLOSSARY.md)

## What's in here

| Path | What it is |
|---|---|
| `index.html` | Home page, with the rice plant that grows as you scroll |
| `varieties/`, `varieties/<slug>/` | Seed Varieties list and one page per variety |
| `about/`, `faq/`, `contact/` | About, FAQ, and Contact with the enquiry form |
| `404.html` | Page-not-found (GitHub Pages serves it for any missing URL) |
| `assets/css/styles.css` | All styles and design tokens |
| `assets/js/` | `main.js` (mobile menu), `grow.js` (home scroll animation), `contact.js` (enquiry form) |
| `assets/img/` | Logo, icons, photos, and `growth/` (the 17 plant frames) |
| `_build/content.json` | **All editable content:** phone, address, hours, varieties, FAQ answers, About text |
| `_build/build.py` | Turns `content.json` into the HTML pages |
| `_config.yml` | Keeps the planning docs and `_build/` off the public site |

## Preview locally

```sh
python3 -m http.server 8000
```

Open <http://localhost:8000>. Use a local server rather than opening the files directly, because the
links point to folders such as `varieties/`.

## Change the content

1. Edit `_build/content.json`. For example, fill in a variety's `maturity`, `yield`, `seed_class` or
   `bags`. Leave a value as `null` to show *To be confirmed*.
2. Rebuild the pages:
   ```sh
   python3 _build/build.py
   ```
3. Preview, then commit the changed `.html` files together with `content.json`.

The HTML pages are generated, so don't edit them by hand: the next build would overwrite your
changes. Style and script changes go straight into `assets/`. After changing CSS or JS, bump
`ASSET_V` in `_build/build.py` and rebuild, so returning visitors get the new files.

## Deploy to GitHub Pages

1. Create a repository on GitHub and push this folder to its `main` branch.
2. In the repository, go to **Settings → Pages**. Under **Build and deployment**, choose
   **Deploy from a branch**, branch `main`, folder `/ (root)`, then **Save**.
3. After a minute the site is live at `https://<user>.github.io/<repo>/`.
4. Put that address in `_build/content.json` as `site.url` (for example
   `"https://<user>.github.io/<repo>"`, with no trailing slash), rebuild and push. This adds
   canonical links, social-share image links, `sitemap.xml`, and a fixed base path for the 404 page.

All links are relative, so the site works both at a project address (`/<repo>/`) and on a custom
domain. For a custom domain, add it under **Settings → Pages → Custom domain** (GitHub creates a
`CNAME` file), then set `site.url` to `https://your-domain` and rebuild.

## Connect the enquiry form

GitHub Pages can't receive form submissions. Out of the box the form validates and shows the
"Salamat!" confirmation, **but nothing is sent anywhere**. Before launch, connect it to a form
service, for example [Formspree](https://formspree.io):

1. Create a form there and copy its endpoint (such as `https://formspree.io/f/abcdwxyz`).
2. Set `site.form_endpoint` in `_build/content.json` to that endpoint, and rebuild.

The form then posts each enquiry to that address and shows the confirmation only after the service
accepts it. If sending fails, it asks the visitor to call or text instead.

## Notes

- **Fonts:** loaded from Google Fonts. Instrument Serif for headlines, DM Sans for text, and Cinzel
  for the "Leonzon Seedgrower" wordmark (the closest free match to the logo lettering).
- **Photos:** from Pexels (free to use, no attribution required). The rice plant frames were
  generated for this site.
- **Performance:** images are WebP with fixed dimensions, and below-the-fold images load lazily. The
  home page loads the first plant frame immediately and the other 16 after the page has loaded.
- **Accessibility:** includes a skip link, visible focus styles, labelled form fields, FAQ items
  built from native `<details>` elements, and support for reduced-motion settings.
