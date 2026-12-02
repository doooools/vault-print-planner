# Search engines and link previews

How the live page (https://doooools.github.io/vault-print-planner/) presents itself to search engines and to the
apps that show a preview of a shared link (Discord, Reddit, WhatsApp, X, Facebook, LinkedIn, Slack…). Set up on
2026-11-24 (Dols: "Est-ce que tu peux t'occuper du référencement"). It only counts once on `main`.

## In the page (`src/template.html`, `<head>`)
- `<title>`: "3D Vault Configurator: design and print Vault by USSA in 3D". The name first, then what it is for, in the
  words people search ("Vault", "USSA", "3D", "print"). The preprod puts "Preprod · " before it.
- `<meta name="description">`: under 160 characters, what Google shows under the title.
- `<link rel="canonical">`: the live address, on the preprod too, so the two copies never compete.
- Open Graph and Twitter card: name, a shorter description, the live address and the card
  `docs/images/social.png` (1200 × 630). The image is read from `main` on GitHub
  (`raw.githubusercontent.com/…/main/docs/images/social.png`), because the published site holds only the page and its
  part pictures (`pages.yml`). Made by `tools/social-card/` (`node tools/social-card/make.js`): the page's fonts and
  a stack drawn in its colours, no render of USSA's parts (CLAUDE.md "Hard rules").
- Structured data (`application/ld+json`, schema.org `WebApplication`): name, description, free, browser, features,
  author, the original planner it is based on (`isBasedOn`, Romy's), the MIT licence, the repository. No rating: there
  are none to give, and a made-up one breaks Google's rules.
- `<noscript>`: what the configurator does, for a browser without JavaScript and for the crawlers that don't run it.
  Invisible otherwise: no notice on screen (Dols removed the footer on purpose).
- The preprod keeps its robots `noindex` (head script, `VPP_PRE`). Its striped strip is `hidden` in the HTML and shown
  by the CSS on the preprod only, so a crawler that reads the HTML without its styles never takes the live page for a
  test version (2026-12-02).
- `google-site-verification` (Dols, 2026-11-24): the Search Console tag of the URL-prefix property. Keep it, or the
  property is no longer verified. Google reads it on the live site only, so it verifies once on `main`.

## The sitemap (Dols, 2026-12-02)
`pages.yml` writes `sitemap.xml` at the site's root each time it publishes:
https://doooools.github.io/vault-print-planner/sitemap.xml, the live page alone, its `lastmod` the date of `main`'s
last commit. It is written by the workflow, not committed, so its date never goes stale; there is none under
`preprod/` (kept out by its `noindex`). A project site's robots.txt is ignored, so nothing points crawlers to it:
it is submitted once in Search Console (Sitemaps) and Bing Webmaster Tools (Sitemaps). For a site of one page it adds
little: Google found the page without it. What it gives is a date that tells the engines the page changed, so they
come back sooner after a release.

## What there is not, and why
- **No robots.txt.** Crawlers read it only at the root of the host (`doooools.github.io/robots.txt`), which belongs
  to a `doooools.github.io` repository, not to this one. A file in this site would be ignored. With none, everything is
  allowed, which is what we want; the preprod is kept out by its `noindex`.
- **No tracking script, no cookie.** Search Console and Bing Webmaster Tools only need a verification tag in `<head>`.

## What only Dols can do
1. **Repository's About** (github.com/doooools/vault-print-planner, the gear next to "About"):
   - Description: `3D configurator for Vault by USSA: design your stacks in 3D and in your colors, get the exact STL files and print them plate by plate. Free, in the browser.`
   - Website: `https://doooools.github.io/vault-print-planner/`
   - Topics: `vault`, `ussa`, `3d-printing`, `configurator`, `stl`, `bambu-studio`, `modular-storage`, `threejs`,
     `gridfinity`, `storage-system`, `vault-configurator`, `ussa-vault`.
2. **Repository's social preview** (Settings › General › Social preview › Edit): upload `docs/images/social.png`.
   A link to the repository then shows the same card.
3. **Google Search Console** (https://search.google.com/search-console): add a "URL prefix" property for
   `https://doooools.github.io/vault-print-planner/`, choose "HTML tag", and give the `content="…"` value to a thread:
   it goes in `<head>` as `<meta name="google-site-verification" content="…">`, then to `main`. Once verified: URL
   inspection › Request indexing. **Bing Webmaster Tools** (https://www.bing.com/webmasters) can then import the site
   from Search Console (also used by DuckDuckGo and ChatGPT search).
4. **Links to the page** are what makes it rank: the README, the YouTube video's description, a post on the Vault
   communities (USSA's Discord, r/3Dprinting, r/BambuLab), the Printables / MakerWorld pages of one's own prints.

## Where it stood on 2026-12-02
Dols: "J'aimerais que n'importe qui qui cherche un configurateur pour le vault, tombe sur le mien".
- Google has the page: Search Console says "La page est indexée", last crawled 2026-11-25 (with `main`'s old head: the
  SEO head is on `preprod` until the next preprod → main), 32 impressions, 5 clicks, average position 3.4 over its
  first week, all on narrow searches. Broad searches ("Vault USSA configurator", "Vault configurator 3D") showed the
  repository (with an older About text) and rivals' pages, not the page. Bing Webmaster Tools imported the site from
  Search Console on 2026-12-02.
- After the next preprod → main: Search Console › URL inspection › Request indexing, so Google reads the new head.
- At least sixteen other Vault configurators are on GitHub, several with "vault-configurator" in their address, which
  matches the search word for word (marcelfarres/vault-configurator, 32 stars, and its forks; WangNingkai's
  Vault-Workbench, 42 stars, on vercel.app; vault.yanrui.top; VaultForge; arasoi/VaultConfigurator; VAULTaway;
  lab10ft6…). Ours had 1 star and 1 fork.
- What moves it most, in order: (1) the new head live and re-crawled (above); (2) links from where Vault people are (USSA's Discord, Reddit,
  MakerWorld / Printables, the video's description, Romy's README) and stars; (3) the repository's About and topics
  (above); (4) a word "configurator" in the address (a custom domain or a renamed repository), which moves the saved
  projects and the picked folder to another origin: Dols's decision, with a way to carry them over.

## Checking it
- Preview of a shared link: https://www.opengraph.xyz/url/https%3A%2F%2Fdoooools.github.io%2Fvault-print-planner%2F
  (or paste the link in a Discord message to oneself).
- Structured data: https://search.google.com/test/rich-results and https://validator.schema.org/.
- Indexed or not: search `site:doooools.github.io/vault-print-planner` on Google.
