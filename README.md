# Debbie O'Brien Casting — debbieobrien.net

A static portfolio website for Debbie O'Brien Casting, built around Debbie's West End, touring and screen credits. It has no framework and no runtime dependencies, so any static host can serve it.

## Pages

| URL | Page |
| --- | --- |
| `/` | Home: hero, scrolling production reel, selected work, cruise line clients, company intro |
| `/our-shows.html` | Portfolio of recent productions with filters and a lightbox, then Debbie's earlier credits |
| `/our-team.html` | The team |
| `/contact.html` | Email, phone, postal address and direct contacts |
| `/404.html` | Not-found page (`noindex`) |

The page URLs match the previous site, so existing search rankings and inbound links carry over.

## Editing content

All content lives in `_data/`:

- `_data/site.json`: company name, email, phone, address, social links
- `_data/shows.json`: the portfolio. `category` is `london`, `uk`, `international` or `cruise`. `role` (optional, e.g. "Children's casting") and `venue` make up the caption. Set `featured: true` to show a production on the home page; nine featured productions fill the home grid exactly. `tile` is `light` for artwork on a white background and `dark` otherwise, and `bg` is the colour behind the artwork (match its edge colour). `cruise_lines` holds the logos in the home page's cruise strip.
- `_data/team.json`: team members. The first entry is shown as the lead, with `summary` (home page) and `bio` (team page).
- `_data/credits.json`: Debbie's full credits list, grouped, as shown on the Our Shows page. `sources` records where each credit was verified.

After editing, rebuild:

```bash
python3 build.py
```

This regenerates every `.html` page plus `sitemap.xml`, `robots.txt`, `site.webmanifest` and `favicon.svg`. It needs only the Python standard library.

### Adding a production

1. Add the artwork to `assets/img/shows/<slug>.jpg`, at most 900px on the long edge.
2. Create the WebP versions, `<slug>.webp` and `<slug>-480.webp` (480px wide), for example with `cwebp -q 80`.
3. Add an entry to `_data/shows.json` with the image's `width` and `height`.
4. Run `python3 build.py`.

## SEO

- A unique `<title>` and meta description on every page, kept within search snippet lengths
- Canonical URLs on the `https://www.` host
- Open Graph and Twitter card tags, with a 1200×630 share image (`assets/img/og-image.jpg`)
- JSON-LD structured data: `ProfessionalService` (the business, with address, phone, email and social profiles), `WebSite`, a page type for each page, `BreadcrumbList`, a `Person` for each team member, and an `ItemList` of productions
- `sitemap.xml` with image entries, and `robots.txt`
- Semantic HTML: one `<h1>` per page, landmarks, breadcrumbs, and descriptive alt text on every image
- Performance: self-hosted fonts that are preloaded, responsive WebP images with JPEG fallbacks, explicit image dimensions (no layout shift) and lazy loading below the fold
- Accessibility: skip link, visible focus styles, reduced-motion support, and a keyboard-operable lightbox

Lighthouse (mobile) scores on a local server: SEO 100, Accessibility 100 and Best Practices 100 on every page, and Performance 96–100.

## Hosting

Upload the repository root as the site root. The repository includes configuration for common hosts:

- `.htaccess` (Apache): forces HTTPS and `www`, adds 301 redirects, compression, caching and the 404 page
- `_headers` and `_redirects` (Netlify or Cloudflare Pages): caching and redirects

`priscilla-the-party.html` from the old site permanently redirects (301) to `/our-shows.html`.

After launch, submit `https://www.debbieobrien.net/sitemap.xml` in Google Search Console and Bing Webmaster Tools.

## Credits

The fonts are Cormorant Garamond and Inter, both under the SIL Open Font License. Production artwork is © the respective producers.
