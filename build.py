#!/usr/bin/env python3
"""Static site generator for debbieobrien.net.

Edit the content in _data/*.json, then run:

    python3 build.py

This regenerates every HTML page, sitemap.xml, robots.txt and site.webmanifest
in the repository root. Uses only the Python standard library.
"""

import datetime
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
DATA = ROOT / "_data"

site = json.loads((DATA / "site.json").read_text(encoding="utf-8"))
shows_data = json.loads((DATA / "shows.json").read_text(encoding="utf-8"))
team = json.loads((DATA / "team.json").read_text(encoding="utf-8"))["team"]
credits = json.loads((DATA / "credits.json").read_text(encoding="utf-8"))
CREDIT_GROUPS = credits["groups"]

SHOWS = shows_data["shows"]
MAIN_SHOWS = [s for s in SHOWS if not s.get("assisted")]
ASSISTED_SHOWS = [s for s in SHOWS if s.get("assisted")]
CATEGORIES = shows_data["categories"]
CRUISE_LINES = shows_data["cruise_lines"]
BASE = site["url"].rstrip("/")
TODAY = datetime.date.today()
ASSET_VERSION = TODAY.strftime("%Y%m%d")


def e(text):
    return html.escape(str(text), quote=True)


def t(text):
    """Escape for visible text, with typographic apostrophes."""
    return e(str(text).replace("'", "\u2019"))


def absolute(path):
    return BASE + "/" + path.lstrip("/") if path else BASE + "/"


def slugify(name):
    return "".join(c if c.isalnum() else "-" for c in name.lower().replace("'", "")).strip("-")


def initials(name):
    return "".join(p[0] for p in name.replace("'", "").split()[:2]).upper()


def show_meta(show):
    return " · ".join(x for x in (show.get("role"), show.get("venue")) if x) or CATEGORIES[show["category"]]


def show_alt(show):
    if show.get("logo"):
        return f"{show['title']} logo"
    return f"{show['title']} production artwork"


# ---------------------------------------------------------------- icons

LOGO_SVG = (
    '<svg viewBox="0 0 48 48" aria-hidden="true" focusable="false">'
    '<circle cx="24" cy="24" r="23" fill="#f3efe8"/>'
    '<circle cx="24" cy="24" r="19.5" fill="none" stroke="#2c7ace" stroke-width="0.75"/>'
    '<text x="24" y="28.6" text-anchor="middle" font-family="Inter, Helvetica, Arial, sans-serif" '
    'font-size="12.5" font-weight="500" letter-spacing="0.6" fill="#2c7ace">DOB</text></svg>'
)

ICON = {
    "facebook": '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M13.5 21v-7.5h2.5l.4-3h-2.9V8.6c0-.9.3-1.5 1.5-1.5h1.6V4.4c-.3 0-1.2-.1-2.3-.1-2.3 0-3.9 1.4-3.9 4v2.2H7.9v3h2.5V21z"/></svg>',
    "x": '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M17.8 3h3.1l-6.8 7.8 8 10.2h-6.3l-4.9-6.4L5.3 21H2.2l7.3-8.3L1.8 3h6.4l4.4 5.8zm-1.1 16.2h1.7L7.4 4.7H5.6z"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M3 5h18a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1zm1 2.4V17h16V7.4l-8 5.3zM5.6 7l6.4 4.2L18.4 7z"/></svg>',
}

NAV = [
    ("index.html", "", "Home"),
    ("our-shows.html", "our-shows.html", "Our Shows"),
    ("our-team.html", "our-team.html", "Our Team"),
    ("contact.html", "contact.html", "Contact"),
]

ADDR = site["address"]
ADDRESS_LINES = [ADDR["street"], f"{ADDR['locality']}, {ADDR['near']}", ADDR["region"], ADDR["postcode"]]
MAPS_URL = "https://www.google.com/maps/search/?api=1&query=" + "+".join(
    f"{ADDR['street']} {ADDR['locality']} {ADDR['postcode']}".split()
)

# ---------------------------------------------------------------- structured data

ORG_ID = BASE + "/#organization"
WEBSITE_ID = BASE + "/#website"


def person_id(member):
    return f"{BASE}/our-team.html#{slugify(member['name'])}"


def org_node():
    a = site["address"]
    return {
        "@type": "ProfessionalService",
        "@id": ORG_ID,
        "name": site["name"],
        "alternateName": site["short"],
        "description": "Casting for the West End, UK and international tours, opera, television and film, and children's casting and administration.",
        "areaServed": [{"@type": "City", "name": "London"}, {"@type": "City", "name": "Paris"}],
        "url": BASE + "/",
        "logo": {"@type": "ImageObject", "url": absolute("assets/img/logo-512.png"), "width": 512, "height": 512},
        "image": absolute("assets/img/og-image.jpg"),
        "email": site["email"],
        "telephone": site["phone_intl"],
        "address": {
            "@type": "PostalAddress",
            "streetAddress": a["street"],
            "addressLocality": a["locality"],
            "addressRegion": a["region"],
            "postalCode": a["postcode"],
            "addressCountry": a["country"],
        },
        "employee": [{"@id": person_id(m)} for m in team],
        "knowsAbout": ["West End casting", "Theatre casting", "Musical theatre casting", "Opera casting", "TV casting", "Film casting", "Children's casting", "Children's administration", "French-speaking casting", "Casting in Paris"],
        "sameAs": [site["social"]["facebook"], site["social"]["twitter"]],
    }


def website_node():
    return {
        "@type": "WebSite",
        "@id": WEBSITE_ID,
        "url": BASE + "/",
        "name": site["name"],
        "publisher": {"@id": ORG_ID},
        "inLanguage": "en-GB",
    }


def person_node(m):
    node = {
        "@type": "Person",
        "@id": person_id(m),
        "name": m["name"],
        "jobTitle": m["role"],
        "worksFor": {"@id": ORG_ID},
    }
    if m.get("lead"):
        node["description"] = m.get("summary", m["role"])
    if m.get("photo"):
        node["image"] = absolute(m["photo"])
    if m.get("email"):
        node["email"] = m["email"]
    return node


def breadcrumb_node(canonical, trail):
    return {
        "@type": "BreadcrumbList",
        "@id": canonical + "#breadcrumb",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": url}
            for i, (name, url) in enumerate(trail)
        ],
    }


def jsonld(graph):
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)
    return '<script type="application/ld+json">\n' + data.replace("</", "<\\/") + "\n</script>"


# ---------------------------------------------------------------- layout


def head(page):
    canonical = absolute(page["path"])
    og_image = absolute(page.get("og_image", "assets/img/og-image.jpg"))
    robots = "noindex, follow" if page.get("noindex") else "index, follow, max-image-preview:large, max-snippet:-1"
    preload_img = ""
    if page.get("preload_image"):
        preload_img = f'\n<link rel="preload" as="image" href="{e(page["preload_image"])}" fetchpriority="high">'
    canonical_tag = "" if page.get("noindex") else f'\n<link rel="canonical" href="{e(canonical)}">'
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(page['title'])}</title>
<meta name="description" content="{e(page['description'])}">
<meta name="robots" content="{robots}">{canonical_tag}
<meta name="theme-color" content="#0b1220">
<meta name="format-detection" content="telephone=no">

<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(site['name'])}">
<meta property="og:locale" content="en_GB">
<meta property="og:title" content="{e(page.get('og_title', page['title']))}">
<meta property="og:description" content="{e(page['description'])}">
<meta property="og:url" content="{e(canonical)}">
<meta property="og:image" content="{e(og_image)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(site['name'])}: {e(site['tagline'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="{e(site['social']['twitter_handle'])}">
<meta name="twitter:title" content="{e(page.get('og_title', page['title']))}">
<meta name="twitter:description" content="{e(page['description'])}">
<meta name="twitter:image" content="{e(og_image)}">

<link rel="icon" href="favicon.ico" sizes="32x32">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
<link rel="preload" href="assets/fonts/cormorant-garamond.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>{preload_img}
<link rel="stylesheet" href="assets/css/style.css?v={ASSET_VERSION}">
{jsonld(page['graph'])}
</head>"""


def header(active):
    items = []
    for file, _, label in NAV:
        cur = ' aria-current="page"' if file == active else ""
        items.append(f'<li><a href="{file if file != "index.html" else "./"}"{cur}>{label}</a></li>')
    return f"""<body>
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="./">
      {LOGO_SVG}
      <span class="brand-name">Debbie O&rsquo;Brien<small>Casting</small></span>
    </a>
    <nav class="site-nav" aria-label="Main">
      <ul>
        {''.join(items)}
      </ul>
    </nav>
  </div>
</header>
"""


def footer(extra=""):
    nav = "".join(f'<li><a href="{f if f != "index.html" else "./"}">{label}</a></li>' for f, _, label in NAV)
    return f"""
<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div class="footer-brand">
        <a class="brand" href="./">
          {LOGO_SVG}
          <span class="brand-name">Debbie O&rsquo;Brien<small>Casting</small></span>
        </a>
        <p>Casting for theatre, TV and film, and children&rsquo;s casting and administration.</p>
        <div class="social">
          <a href="{e(site['social']['facebook'])}" rel="noopener" target="_blank" aria-label="Debbie O'Brien Casting on Facebook">{ICON['facebook']}</a>
          <a href="{e(site['social']['twitter'])}" rel="noopener" target="_blank" aria-label="Debbie O'Brien Casting on X (Twitter)">{ICON['x']}</a>
          <a href="mailto:{e(site['email'])}" aria-label="Email Debbie O'Brien Casting">{ICON['mail']}</a>
        </div>
      </div>
      <div>
        <h2>Explore</h2>
        <ul>{nav}</ul>
      </div>
      <div>
        <h2>Contact</h2>
        <ul>
          <li><a href="mailto:{e(site['email'])}">{e(site['email'])}</a></li>
          <li><a href="tel:{e(site['phone_href'])}">{e(site['phone_display'])}</a></li>
        </ul>
      </div>
    </div>
    <div class="footer-base">
      <span>&copy; {TODAY.year} {e(site['name'])}. All rights reserved.</span>
      <span>Production artwork &copy; the respective producers.</span>
    </div>
  </div>
</footer>
{extra}<script src="assets/js/main.js?v={ASSET_VERSION}" defer></script>
</body>
</html>
"""


def breadcrumb_html(trail):
    parts = []
    for i, (name, url) in enumerate(trail):
        if i == len(trail) - 1:
            parts.append(f'<li><span aria-current="page">{e(name)}</span></li>')
        else:
            href = url.replace(BASE + "/", "") or "./"
            parts.append(f'<li><a href="{e(href)}">{e(name)}</a></li>')
    return f'<nav class="breadcrumb" aria-label="Breadcrumb"><ol>{"".join(parts)}</ol></nav>'


def work_tile(show, link, heading="h3", eager=False, lightbox=False, sizes="(max-width: 560px) 50vw, (max-width: 1100px) 33vw, 300px"):
    light = " is-light" if show["tile"] == "light" else ""
    frame = f'<div class="work-frame{light}" style="background-color:{e(show["bg"])}">'
    lb = f' data-lightbox-item data-title="{e(show["title"])}" data-meta="{e(show_meta(show))}"' if lightbox else ""
    return f"""<figure class="work">
  <a href="{e(link)}"{lb}>
    {frame}
      {picture(show['image'], show_alt(show), show['width'], show['height'], "eager" if eager else "lazy", sizes)}
    </div>
    <figcaption><{heading}>{t(show['title'])}</{heading}><span class="meta">{e(show_meta(show))}</span></figcaption>
  </a>
</figure>"""


def webp(path, small=False):
    base = path.rsplit(".", 1)[0]
    if small and (ROOT / f"{base}-480.webp").exists():
        return f"{base}-480.webp"
    return f"{base}.webp"


def picture(src, alt, width, height, loading="lazy", sizes=None, attrs="", intrinsic_width=None, priority=None):
    """<picture> with responsive WebP sources and a JPEG fallback.

    width/height are the rendered attributes; intrinsic_width is the real pixel
    width of the full-size file (defaults to width) for the srcset descriptor.
    """
    base = src.rsplit(".", 1)[0]
    srcset = f"{base}.webp {intrinsic_width or width}w"
    if (ROOT / f"{base}-480.webp").exists():
        srcset = f"{base}-480.webp 480w, " + srcset
    sizes_attr = f' sizes="{sizes}"' if sizes else ""
    prio = ' fetchpriority="high"' if (priority if priority is not None else loading == "eager") else ""
    return (
        f'<picture><source type="image/webp" srcset="{e(srcset)}"{sizes_attr}>'
        f'<img src="{e(src)}" alt="{e(alt)}" width="{width}" height="{height}" loading="{loading}"{prio} decoding="async"{attrs}></picture>'
    )


def write(name, content):
    (ROOT / name).write_text(content, encoding="utf-8")
    print("wrote", name)


# ---------------------------------------------------------------- pages


def build_home():
    canonical = absolute("")
    featured = [s for s in MAIN_SHOWS if s["featured"]]
    stage = [s for s in SHOWS if s["category"] != "cruise"]
    cruise = CRUISE_LINES
    lead = team[0]

    def marquee_set(hidden):
        out = []
        for i, s in enumerate(stage):
            h = 150
            w = round(s["width"] * h / s["height"])
            alt = "" if hidden else show_alt(s)
            load = "lazy" if hidden or i > 5 else "eager"
            pic = picture(s["image"], alt, w, h, load, sizes=f"{w}px", intrinsic_width=s["width"], priority=False)
            out.append(f"<figure>{pic}</figure>")
        return "".join(out)

    page = {
        "path": "",
        "title": "Debbie O'Brien Casting | West End, Touring, TV & Film",
        "og_title": "Debbie O'Brien Casting",
        "description": "Casting director Debbie O'Brien and team: West End and touring musicals, opera, TV, film and children's casting. Credits include Grease and The Choir of Man.",
        "graph": [
            org_node(),
            website_node(),
            person_node(lead),
            {
                "@type": "WebPage",
                "@id": canonical + "#webpage",
                "url": canonical,
                "name": "Debbie O'Brien Casting | West End, Touring, TV & Film",
                "isPartOf": {"@id": WEBSITE_ID},
                "about": {"@id": ORG_ID},
                "primaryImageOfPage": {"@type": "ImageObject", "url": absolute("assets/img/og-image.jpg")},
                "inLanguage": "en-GB",
            },
        ],
    }

    featured_html = "\n".join(
        f'<li>{work_tile(s, "our-shows.html#" + s["slug"])}</li>' for s in featured
    )
    recent = next(g for g in CREDIT_GROUPS if g["id"] == "recent")["items"]
    recent_html = "\n".join(
        f'<li><strong>{t(c["title"])}</strong><span>{t(c["venue"])}{" &middot; " + t(c["note"]) if c.get("note") else ""}</span></li>'
        for c in recent[:4]
    )
    stages = ["London Palladium", "Victoria Palace", "Old Vic", "Royal Albert Hall", "Apollo Victoria", "Shaftesbury",
              "Prince of Wales", "Savoy", "Dominion", "Aldwych", "Peacock", "Soho Place", "Barbican", "Arts Theatre", "Hampstead Theatre"]
    stages_html = " ".join(
        f'<span class="stage">{t(s)}{"" if i == len(stages) - 1 else " <i aria-hidden=\"true\">&middot;</i>"}</span>'
        for i, s in enumerate(stages)
    )
    cruise_html = "\n".join(
        f'<li>{picture(s["image"], s["name"] + " logo", s["width"], s["height"], sizes="(max-width: 480px) 50vw, 300px")}</li>'
        for s in cruise
    )

    body = f"""
<main id="main">
  <section class="hero" aria-labelledby="hero-title">
    <div class="wrap hero-grid">
      <div>
        <p class="eyebrow">Casting Director</p>
        <h1 id="hero-title">Debbie O&rsquo;Brien <em>Casting</em></h1>
      </div>
      <div class="hero-side">
        <p class="hero-lead">Casting for the West End, UK and international tours, opera, television and film, alongside children&rsquo;s casting and administration.</p>
        <div class="btn-row">
          <a class="btn btn-solid" href="our-shows.html">View our work</a>
          <a class="btn btn-ghost" href="contact.html">Get in touch</a>
        </div>
      </div>
    </div>
  </section>

  <section class="marquee" aria-label="Productions we have cast">
    <div class="marquee-track">
      {marquee_set(False)}
      <div aria-hidden="true" style="display:contents">{marquee_set(True)}</div>
    </div>
  </section>

  <section class="section" aria-labelledby="work-title">
    <div class="wrap">
      <div class="section-head">
        <div>
          <p class="eyebrow">Portfolio</p>
          <h2 id="work-title">Selected work</h2>
          <p>Musicals, plays, world tours and live spectaculars cast by our team.</p>
        </div>
        <a class="link-arrow" href="our-shows.html">Full portfolio <span aria-hidden="true">&rarr;</span></a>
      </div>
      <ul class="grid grid-featured">
        {featured_html}
      </ul>
    </div>
  </section>

  <section class="section section-alt" aria-labelledby="recent-title">
    <div class="wrap stages">
      <div>
        <p class="eyebrow">Recent credits</p>
        <h2 id="recent-title" class="visually-hidden">Recent credits</h2>
        <ul class="recent-list">
          {recent_html}
        </ul>
      </div>
      <div>
        <p class="eyebrow">London stages</p>
        <p class="stage-names">{stages_html}</p>
        <a class="link-arrow" href="our-shows.html#credits">All credits <span aria-hidden="true">&rarr;</span></a>
      </div>
    </div>
  </section>

  <section class="section" aria-labelledby="cruise-title">
    <div class="wrap">
      <div class="section-head">
        <div>
          <p class="eyebrow">Entertainment at sea</p>
          <h2 id="cruise-title">Cruise line casting</h2>
          <p>Casting performers for the entertainment programmes of leading cruise lines.</p>
        </div>
      </div>
      <ul class="clients">
        {cruise_html}
      </ul>
    </div>
  </section>

  <section class="section section-alt" aria-labelledby="about-title">
    <div class="wrap split">
      <div class="split-media">
        {picture(lead['photo'], "Debbie O'Brien, Casting Director", lead['width'], lead['height'])}
      </div>
      <div>
        <p class="eyebrow">Casting Director</p>
        <h2 id="about-title">Debbie O&rsquo;Brien</h2>
        <p>{t(lead['summary'])}</p>
        <ul class="services">
          <li>Theatre casting</li>
          <li>TV &amp; film casting</li>
          <li>Children&rsquo;s casting &amp; administration</li>
          <li>Paris &amp; French-speaking casting</li>
        </ul>
        <div class="btn-row">
          <a class="link-arrow" href="our-team.html#debbie-obrien">Debbie&rsquo;s biography <span aria-hidden="true">&rarr;</span></a>
          <a class="link-arrow" href="our-team.html">Meet the team <span aria-hidden="true">&rarr;</span></a>
        </div>
      </div>
    </div>
  </section>

  <section class="cta" aria-labelledby="cta-title">
    <div class="wrap">
      <h2 id="cta-title">Casting a production?</h2>
      <p>Talk to the office about theatre, TV, film and children&rsquo;s casting.</p>
      <div class="btn-row">
        <a class="btn btn-solid" href="mailto:{e(site['email'])}">{e(site['email'])}</a>
        <a class="btn btn-ghost" href="tel:{e(site['phone_href'])}">{e(site['phone_display'])}</a>
      </div>
    </div>
  </section>
</main>
"""
    write("index.html", head(page) + "\n" + header("index.html") + body + footer())


def build_shows():
    path = "our-shows.html"
    canonical = absolute(path)
    trail = [("Home", BASE + "/"), ("Our Shows", canonical)]
    title = "Our Shows: Credits & Portfolio | Debbie O'Brien Casting"
    desc = "Recent productions cast by Debbie O'Brien Casting, including The Choir of Man, The Bodyguard and Starlight Express, plus her West End and touring credits."

    item_list = {
        "@type": "ItemList",
        "@id": canonical + "#productions",
        "name": "Productions cast by Debbie O'Brien Casting",
        "numberOfItems": len(SHOWS),
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": i + 1,
                "url": f"{canonical}#{s['slug']}",
                "item": {
                    "@type": "Organization" if s.get("logo") else "CreativeWork",
                    "name": s["title"],
                    "image": absolute(s["image"]),
                },
            }
            for i, s in enumerate(SHOWS)
        ],
    }
    page = {
        "path": path,
        "title": title,
        "description": desc,
        "graph": [
            org_node(),
            website_node(),
            {
                "@type": "CollectionPage",
                "@id": canonical + "#webpage",
                "url": canonical,
                "name": title,
                "description": desc,
                "isPartOf": {"@id": WEBSITE_ID},
                "about": {"@id": ORG_ID},
                "breadcrumb": {"@id": canonical + "#breadcrumb"},
                "mainEntity": {"@id": canonical + "#productions"},
                "inLanguage": "en-GB",
            },
            breadcrumb_node(canonical, trail),
            item_list,
        ],
    }

    counts = {k: sum(1 for s in MAIN_SHOWS if s["category"] == k) for k in CATEGORIES}
    buttons = [f'<button type="button" data-filter="all" aria-pressed="true">All<span class="count">{len(MAIN_SHOWS)}</span></button>']
    for key, label in CATEGORIES.items():
        buttons.append(
            f'<button type="button" data-filter="{key}" aria-pressed="false">{e(label)}<span class="count">{counts[key]}</span></button>'
        )
    tiles = "\n".join(
        f'<li id="{s["slug"]}" data-category="{s["category"]}">{work_tile(s, s["image"], heading="h2", eager=i < 4, lightbox=True)}</li>'
        for i, s in enumerate(MAIN_SHOWS)
    )
    assisted_tiles = "\n".join(
        f'<li id="{s["slug"]}">{work_tile(s, s["image"], heading="h3", lightbox=True)}</li>'
        for s in ASSISTED_SHOWS
    )
    def credit(c):
        meta = " &middot; ".join(t(x) for x in (c.get("venue"), c.get("note")) if x)
        meta_html = f'<span>{meta}</span>' if meta else ""
        return f'<li><strong>{t(c["title"])}</strong>{meta_html}</li>'

    credits_html = "\n".join(
        f'''<div class="credit-group" id="credits-{g["id"]}">
        <h3>{t(g["label"])}</h3>
        <ul class="credit-list{' compact' if not any(c.get('venue') for c in g['items']) else ''}">{"".join(credit(c) for c in g["items"])}</ul>
      </div>'''
        for g in CREDIT_GROUPS
        if g["id"] != "recent"  # the recent credits are the portfolio above
    )
    lightbox = """<dialog class="lightbox" data-lightbox aria-label="Production artwork">
  <div class="lightbox-inner">
    <figure>
      <img src="data:," alt="">
      <figcaption><strong data-lb-title></strong><span data-lb-meta></span></figcaption>
    </figure>
    <button type="button" class="lb-btn lb-close" aria-label="Close">&times;</button>
    <button type="button" class="lb-btn lb-prev" aria-label="Previous production">&larr;</button>
    <button type="button" class="lb-btn lb-next" aria-label="Next production">&rarr;</button>
  </div>
</dialog>
"""
    body = f"""
<main id="main">
  <section class="page-head">
    <div class="wrap">
      {breadcrumb_html(trail)}
      <h1>Our Shows</h1>
      <p>Our recent productions, on stage, on tour and at sea, followed by Debbie&rsquo;s earlier credits across the West End, touring, opera and screen.</p>
      <a class="link-arrow" href="#credits">Earlier credits <span aria-hidden="true">&darr;</span></a>
    </div>
  </section>

  <section class="section" aria-label="Portfolio">
    <div class="wrap">
      <div class="filters" data-filters role="toolbar" aria-label="Filter productions" hidden>
        {''.join(buttons)}
      </div>
      <p class="visually-hidden" data-filter-status aria-live="polite"></p>
      <ul class="grid" data-portfolio>
        {tiles}
      </ul>
    </div>
  </section>

  <section class="section section-tight" id="assisted" aria-labelledby="assisted-title">
    <div class="wrap">
      <div class="section-head">
        <div>
          <p class="eyebrow">Alongside other teams</p>
          <h2 id="assisted-title">Productions we have assisted on</h2>
        </div>
      </div>
      <ul class="grid grid-assisted">
        {assisted_tiles}
      </ul>
    </div>
  </section>

  <section class="section section-alt" id="credits" aria-labelledby="credits-title">
    <div class="wrap">
      <div class="section-head">
        <div>
          <p class="eyebrow">Debbie O&rsquo;Brien</p>
          <h2 id="credits-title">Earlier credits</h2>
        </div>
      </div>
      {credits_html}
    </div>
  </section>

  <section class="cta" aria-labelledby="cta-title">
    <div class="wrap">
      <h2 id="cta-title">Casting your next production?</h2>
      <p>Get in touch with the office to discuss your project.</p>
      <div class="btn-row">
        <a class="btn btn-solid" href="contact.html">Contact us</a>
      </div>
    </div>
  </section>
</main>
"""
    write(path, head(page) + "\n" + header(path) + body + footer(lightbox))


def build_team():
    path = "our-team.html"
    canonical = absolute(path)
    trail = [("Home", BASE + "/"), ("Our Team", canonical)]
    title = "Our Team | Debbie O'Brien Casting"
    desc = "Debbie O'Brien's casting credits span the West End, UK tours, opera and television. Meet her and the Debbie O'Brien Casting team."
    lead, rest = team[0], team[1:]
    page = {
        "path": path,
        "title": title,
        "description": desc,
        "preload_image": webp(lead["photo"]),
        "graph": [
            org_node(),
            website_node(),
            {
                "@type": "AboutPage",
                "@id": canonical + "#webpage",
                "url": canonical,
                "name": title,
                "description": desc,
                "isPartOf": {"@id": WEBSITE_ID},
                "about": {"@id": ORG_ID},
                "breadcrumb": {"@id": canonical + "#breadcrumb"},
                "inLanguage": "en-GB",
            },
            breadcrumb_node(canonical, trail),
        ]
        + [person_node(m) for m in team],
    }

    def member(m):
        slug = slugify(m["name"])
        if m.get("photo"):
            photo = f'<div class="member-photo">{picture(m["photo"], m["name"] + ", " + m["role"], m["width"], m["height"])}</div>'
        else:
            photo = f'<div class="member-photo monogram" aria-hidden="true"><span>{initials(m["name"])}</span></div>'
        aka = f'<span class="aka">{e(m["aka"])}</span>' if m.get("aka") else ""
        email = f'<a class="email" href="mailto:{e(m["email"])}">{e(m["email"])}</a>' if m.get("email") else ""
        return f"""<li id="{slug}"><article class="member">
  {photo}
  <h3>{t(m['name'])}</h3>
  <span class="role">{t(m['role'])}</span>{aka}
  {email}
</article></li>"""

    body = f"""
<main id="main">
  <section class="page-head">
    <div class="wrap">
      {breadcrumb_html(trail)}
      <h1>Meet Our Team</h1>
      <p>The people behind every casting, from the first breakdown to the final offer.</p>
    </div>
  </section>

  <section class="section">
    <div class="wrap">
      <article class="lead-member" id="{slugify(lead['name'])}">
        {picture(lead['photo'], lead['name'] + ", " + lead['role'], lead['width'], lead['height'], "eager")}
        <div>
          <h2>{t(lead['name'])}</h2>
          <span class="role">{e(lead['role'])}</span>
          <div class="bio">{"".join(f"<p>{t(p)}</p>" for p in lead.get("bio", []))}</div>
          <ul class="contact-lines">
            <li><a href="tel:{e(site['phone_href'])}">T: {e(site['phone_display'])}</a></li>
            <li><a href="mailto:{e(site['email'])}">{e(site['email'])}</a></li>
          </ul>
        </div>
      </article>

      <h2 class="visually-hidden">The team</h2>
      <ul class="team-grid">
        {''.join(member(m) for m in rest)}
      </ul>
    </div>
  </section>
</main>
"""
    write(path, head(page) + "\n" + header(path) + body + footer())


def build_contact():
    path = "contact.html"
    canonical = absolute(path)
    trail = [("Home", BASE + "/"), ("Contact", canonical)]
    title = "Contact | Debbie O'Brien Casting"
    desc = f"Contact Debbie O'Brien Casting about theatre, TV, film and children's casting: email {site['email']} or call the office on {site['phone_display']}."
    page = {
        "path": path,
        "title": title,
        "description": desc,
        "graph": [
            org_node(),
            website_node(),
            {
                "@type": "ContactPage",
                "@id": canonical + "#webpage",
                "url": canonical,
                "name": title,
                "description": desc,
                "isPartOf": {"@id": WEBSITE_ID},
                "about": {"@id": ORG_ID},
                "breadcrumb": {"@id": canonical + "#breadcrumb"},
                "inLanguage": "en-GB",
            },
            breadcrumb_node(canonical, trail),
        ],
    }
    direct = []
    for m in team:
        if m.get("phone"):
            link = f'<a href="tel:{e(site["phone_href"])}">{e(site["phone_display"])}</a>'
        elif m.get("email"):
            link = f'<a href="mailto:{e(m["email"])}">{e(m["email"])}</a>'
        else:
            continue
        direct.append(
            f'<li><strong>{t(m["name"])}</strong><span class="role">{t(m["role"])}</span>{link}</li>'
        )
    addr = "<br>".join(e(l) for l in ADDRESS_LINES)
    body = f"""
<main id="main">
  <section class="page-head">
    <div class="wrap">
      {breadcrumb_html(trail)}
      <h1>Contact Us</h1>
      <p>Get in touch with the Debbie O&rsquo;Brien Casting office by email, telephone or post.</p>
    </div>
  </section>

  <section class="section">
    <div class="wrap">
      <div class="contact-grid">
        <div class="contact-card">
          <h2>Email</h2>
          <a class="big" href="mailto:{e(site['email'])}">{e(site['email'])}</a>
        </div>
        <div class="contact-card">
          <h2>Office line</h2>
          <a class="big" href="tel:{e(site['phone_href'])}">{e(site['phone_display'])}</a>
          <p class="note">From outside the UK: {e(site['phone_intl'])}</p>
        </div>
        <div class="contact-card">
          <h2>Postal enquiries</h2>
          <address>{t(site['name'])}<br>{addr}</address>
          <a class="link-arrow" href="{e(MAPS_URL)}" rel="noopener" target="_blank">View on map <span aria-hidden="true">&rarr;</span></a>
        </div>
      </div>

      <div class="direct">
        <h2>Direct contacts</h2>
        <ul class="direct-list">
          {''.join(direct)}
        </ul>
      </div>
    </div>
  </section>
</main>
"""
    write(path, head(page) + "\n" + header(path) + body + footer())


def build_404():
    page = {
        "path": "404.html",
        "title": "Page not found | Debbie O'Brien Casting",
        "description": "The page you were looking for could not be found.",
        "noindex": True,
        "graph": [org_node(), website_node()],
    }
    body = """
<main id="main" class="notfound">
  <div class="wrap">
    <p class="eyebrow">Error 404</p>
    <h1>This scene has been cut</h1>
    <p>The page you were looking for has moved or no longer exists.</p>
    <div class="btn-row">
      <a class="btn btn-solid" href="./">Back to home</a>
      <a class="btn btn-ghost" href="our-shows.html">View our shows</a>
    </div>
  </div>
</main>
"""
    # Absolute asset paths so the 404 renders correctly at any URL depth.
    out = head(page) + "\n" + header("") + body + footer()
    for attr in ('href="', 'src="'):
        for prefix in ("assets/", "favicon", "site.webmanifest", "our-", "contact.html", "./"):
            out = out.replace(attr + prefix, attr + "/" + prefix.replace("./", ""))
    write("404.html", out)


def build_sitemap():
    pages = [("", "1.0"), ("our-shows.html", "0.9"), ("our-team.html", "0.7"), ("contact.html", "0.7")]
    entries = []
    for path, prio in pages:
        images = ""
        if path == "our-shows.html":
            images = "".join(
                f"\n    <image:image><image:loc>{e(absolute(s['image']))}</image:loc></image:image>" for s in SHOWS
            )
        elif path == "our-team.html":
            images = "".join(
                f"\n    <image:image><image:loc>{e(absolute(m['photo']))}</image:loc></image:image>"
                for m in team
                if m.get("photo")
            )
        entries.append(
            f"  <url>\n    <loc>{e(absolute(path))}</loc>\n    <lastmod>{TODAY.isoformat()}</lastmod>\n    <priority>{prio}</priority>{images}\n  </url>"
        )
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + "\n".join(entries) + "\n</urlset>\n"
    )
    write("sitemap.xml", xml)
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")


def build_manifest():
    manifest = {
        "name": site["name"],
        "short_name": site["short"],
        "start_url": "/",
        "display": "browser",
        "background_color": "#0b1220",
        "theme_color": "#0b1220",
        "icons": [
            {"src": "/assets/img/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "/assets/img/logo-512.png", "sizes": "512x512", "type": "image/png"},
        ],
    }
    write("site.webmanifest", json.dumps(manifest, indent=2) + "\n")
    write("favicon.svg", LOGO_SVG.replace(' aria-hidden="true" focusable="false"', ' xmlns="http://www.w3.org/2000/svg"') + "\n")


if __name__ == "__main__":
    build_home()
    build_shows()
    build_team()
    build_contact()
    build_404()
    build_sitemap()
    build_manifest()
