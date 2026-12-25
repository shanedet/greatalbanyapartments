#!/usr/bin/env python3
"""Build the Great Albany Apartments static site.

Edits to content go in data/site.json (brand, phone, email) and
data/listings.json (the portfolio). Then run:  python build.py
Never hand-edit generated HTML in site/ -- it gets overwritten.

Templates use {{token}} placeholders rendered by simple string
replacement, so CSS/JS braces are never a problem.
"""
import json
import os
import re
import html as html_mod

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(ROOT, "site")


def load():
    with open(os.path.join(DATA, "site.json"), encoding="utf-8") as f:
        site = json.load(f)
    with open(os.path.join(DATA, "listings.json"), encoding="utf-8") as f:
        listings = json.load(f)
    return site, listings["properties"]


def esc(s):
    return html_mod.escape(str(s), quote=True)


def money(n):
    return "${:,}".format(n)


def bed_word(p):
    lo, hi = p.get("beds_min"), p.get("beds_max")
    def one(n):
        return "Studio" if n == 0 else ("{} BR".format(n) if n < 3 else "3+ BR")
    if lo is None or hi is None:
        return "Various sizes"
    if lo == hi:
        return one(lo)
    return "{}–{}".format(one(lo), one(hi))


def photos_for(slug, limit=None):
    """Image files dropped into site/img/<slug>/. exterior.* (or first file) = card photo."""
    d = os.path.join(OUT, "img", slug)
    if not os.path.isdir(d):
        return []
    files = sorted(f for f in os.listdir(d)
                   if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".avif")))
    if not files:
        return []
    ext = [f for f in files if f.lower().startswith("exterior.")]
    ordered = ext + [f for f in files if f not in ext]
    return ordered[:limit] if limit else ordered


def render(tpl, **kw):
    out = tpl
    for k, v in kw.items():
        out = out.replace("{{" + k + "}}", str(v))
    leftover = re.findall(r"\{\{[a-zA-Z0-9_]+\}\}", out)
    if leftover:
        raise SystemExit("Unrendered tokens in page: {}".format(sorted(set(leftover))))
    return out


# ----------------------------------------------------------------- base shell
BASE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{title}}</title>
<meta name="description" content="{{desc}}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:title" content="{{title}}">
<meta property="og:description" content="{{desc}}">
<meta property="og:type" content="website">
<meta property="og:url" content="{{canonical}}">
<meta property="og:image" content="{{og_image}}">
<meta name="twitter:card" content="summary_large_image">
{{analytics}}
{{extra_head}}
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-head">
  <div class="wrap">
    <a class="brand" href="/">
      <span class="name">{{site_name}}</span>
      <span class="sub">Albany · Capital Region · Beyond</span>
    </a>
    <button class="nav-toggle" aria-expanded="false" aria-controls="mainnav">Menu</button>
    <nav class="nav" id="mainnav" aria-label="Main">
      <a class="plain" href="/listings.html">Available</a>
      <a class="plain" href="/portfolio.html">Our buildings</a>
      <a class="plain" href="/about.html">About</a>
      <a class="plain" href="/faq.html">FAQ</a>
      <a class="plain" href="/contact.html">Contact</a>
      <a class="btn btn-accent nav-payrent" href="{{portal_url}}" target="_blank" rel="noopener">Resident portal</a>
      <a class="btn btn-ghost" href="{{phone_href}}">{{phone}}</a>
    </nav>
  </div>
</header>
{{body}}
<footer class="site-foot">
  <div class="wrap">
    <div class="cols">
      <div>
        <div class="brand">
          <span class="name">{{site_name}}</span>
          <span class="sub">A {{parent_company}} company</span>
        </div>
        <p style="margin-top:16px;max-width:38ch">Locally owned apartments in New York's Capital Region and the Southeast. One landlord, real people, buildings we're proud of.</p>
      </div>
      <div>
        <h4>Apartments</h4>
        <ul>
          <li><a href="/listings.html">Available now</a></li>
          <li><a href="/portfolio.html">All our buildings</a></li>
          {{region_links}}
        </ul>
      </div>
      <div>
        <h4>Contact</h4>
        <ul>
          <li><a href="{{phone_href}}">{{phone}}</a></li>
          <li><a href="mailto:{{email}}">{{email}}</a></li>
          <li>{{office_address}}</li>
          <li>{{office_hours}}</li>
          <li><a href="{{instagram_url}}" target="_blank" rel="noopener">Instagram</a></li>
        </ul>
      </div>
      <div>
        <h4>Tenants</h4>
        <ul>
          <li><a href="/residents.html">Resident portal &amp; pay rent</a></li>
          <li><a href="/review.html">Leave us a review</a></li>
          <li><a href="/contact.html">Send a message</a></li>
          <li><a href="/faq.html">Renter FAQ</a></li>
          <li><a href="/about.html">About us</a></li>
        </ul>
      </div>
    </div>
    <div class="fine">
      <span>© <span id="year">2026</span> {{site_name}}. Equal Housing Opportunity.</span>
      <span><b>{{parent_company}}</b> · greatalbanyapartments.com · <a href="/privacy.html">Privacy</a> · <a href="/terms.html">Terms</a></span>
    </div>
  </div>
</footer>
<script src="/assets/site.js"></script>
</body>
</html>
"""


def region_links(site):
    items = []
    for slug, label in site["regions"].items():
        items.append('<li><a href="/portfolio.html#region:{slug}">{label}</a></li>'.format(slug=slug, label=esc(label)))
    return "\n          ".join(items)


def shell(site, title, desc, body, extra_head="", path="/", og_image=None, noindex=False):
    body = body.replace("<main", '<main id="main"', 1)
    canonical = site["domain"] + path
    og = og_image or (site["domain"] + site.get("og_image_default", ""))
    meta_noindex = '<meta name="robots" content="noindex">' if noindex else ""
    return render(BASE, title=esc(title), desc=esc(desc), body=body,
                  site_name=esc(site["site_name"]), parent_company=esc(site["parent_company"]),
                  phone=esc(site["phone"]), phone_href=esc(site["phone_href"]),
                  email=esc(site["email"]), region_links=region_links(site), extra_head=extra_head,
                  portal_url=esc(site["resident_portal_url"]),
                  office_address=esc(site.get("office_address", "")),
                  office_hours=esc(site.get("office_hours", "")),
                  instagram_url=esc(site.get("instagram_url", "#")),
                  canonical=esc(canonical), og_image=esc(og),
                  analytics=site.get("analytics", ""), meta_noindex=meta_noindex)


def jsonld(data):
    return "<script type=\"application/ld+json\">" + json.dumps(data, indent=2) + "</script>"


# ----------------------------------------------------------------- card
CARD = """<a class="card" href="/properties/{{slug}}.html" data-region="{{region}}" data-beds-min="{{bmin}}" data-beds-max="{{bmax}}" data-search="{{search}}">
  <div class="photo">
    <span class="badge {{status_class}}">{{status_label}}</span>
    {{photo_block}}
  </div>
  <div class="body">
    <h3>{{name}}</h3>
    <div class="loc">{{neighborhood}} · {{city}}, {{state}}</div>
    <div class="facts">
      <span>{{facts_line}}</span>
    </div>
    <div class="facts" style="border:0;padding-top:0;margin-top:-4px">
      <span>{{available}}</span>
    </div>
  </div>
</a>"""


PH_ICON = """<svg class="ph-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 8h3.2L8.4 5h7.2l2.2 3H21v11H3z"/><circle cx="12" cy="13.2" r="3.4"/></svg>"""


def card(p):
    status_label = "Now leasing" if p["status"] == "now-leasing" else "Waitlist"
    ph = photos_for(p["slug"], 1)
    if ph:
        photo_block = ('<img src="/img/{}/{}" alt="{}" loading="lazy">'.format(
            p["slug"], esc(ph[0]), esc(p["name"])))
    else:
        photo_block = ('<span class="ph">' + PH_ICON +
                       '<span class="ph-name">' + esc(p["name"]) +
                       '</span><span class="ph-sub">Photos coming soon</span></span>')
    beds = bed_word(p)
    if p.get("rent_from"):
        facts_line = "<b>{}</b> from <b>{}</b>".format(esc(beds), money(p["rent_from"]))
    else:
        facts_line = "<b>{}</b>".format(esc(beds))
    return render(CARD, slug=p["slug"], region=p["region"],
                  bmin=p.get("beds_min") or 0, bmax=p.get("beds_max") or 99,
                  search=esc((p["name"] + " " + p["city"] + " " + p["neighborhood"] + " " + p["state"]).lower()),
                  status_class="" if p["status"] == "now-leasing" else "waitlist",
                  status_label=status_label, name=esc(p["name"]),
                  neighborhood=esc(p["neighborhood"]), city=esc(p["city"]), state=esc(p["state"]),
                  facts_line=facts_line, available=esc(p["available"]),
                  photo_block=photo_block)


# ----------------------------------------------------------------- home
HOME = """<main>
<section class="hero">
  <div class="wrap">
    <div>
      <p class="kicker">Family-owned. Personally managed.</p>
      <h1>{{tagline}}</h1>
      <p class="lede">We own every building on this site. When you call, you get the owner — not a call center, not an answering service, not a ticket queue.</p>
      <div class="cta-row">
        <a class="btn btn-accent btn-big" href="/listings.html" data-magnetic>Browse apartments</a>
        <a class="btn btn-ghost btn-big" href="/contact.html" data-magnetic>Send a message</a>
      </div>
    </div>
    <div class="hero-art">
      <div class="hero-facts">
        <p class="hf-title">Where we rent</p>
        {{hero_fact_rows}}
      </div>
    </div>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="section-head">
      <div>
        <p class="kicker">Available now</p>
        <h2>Apartments ready to move into</h2>
      </div>
      <a href="/listings.html">View all properties →</a>
    </div>
    <div class="grid">{{featured_cards}}</div>
  </div>
</section>

<section>
  <div class="wrap">
    <p class="kicker">Why renters stay</p>
    <h2>A landlord, not a management company</h2>
    <div class="features">
      <div>
        <div class="num">01</div>
        <h3>Buildings we own ourselves</h3>
        <p>Every property here is owned directly by us. No out-of-state investors, no answering services, no runaround about "corporate policy."</p>
      </div>
      <div>
        <div class="num">02</div>
        <h3>Maintenance that answers</h3>
        <p>Call the number on this site and you get a person who can actually send someone. Most repairs are handled within a day or two, not a ticket queue.</p>
      </div>
      <div>
        <div class="num">03</div>
        <h3>Simple, honest applications</h3>
        <p>Clear rent, clear terms, no junk fees. Apply online or over the phone, and hear back fast — usually the same day.</p>
      </div>
    </div>
  </div>
</section>

<section class="band">
  <div class="wrap">
    <div>
      <h2>Looking for your next place?</h2>
      <p>Tell us what you need — beds, budget, neighborhood — and we'll match you to what's coming open before it's listed anywhere else.</p>
    </div>
    <div style="display:flex;gap:12px;flex-wrap:wrap">
      <a class="btn btn-accent btn-big" href="/contact.html" data-magnetic>Get in touch</a>
      <a class="btn btn-ghost btn-big" href="{{phone_href}}" style="border-color:#4A5260;color:var(--paper)" data-magnetic>Call {{phone}}</a>
    </div>
  </div>
</section>
</main>"""


def build_home(site, props):
    featured = [p for p in props if p["status"] == "now-leasing"][:3] or props[:3]
    rows = []
    for slug, label in site["regions"].items():
        in_region = [p for p in props if p["region"] == slug]
        if not in_region:
            continue
        cities = sorted(set(p["city"] for p in in_region))
        count = len(in_region)
        rows.append('<div class="hf-row"><span class="hf-region">{}</span>'
                    '<span class="hf-meta">{} propert{} · {}</span></div>'.format(
                        esc(label), count, "y" if count == 1 else "ies",
                        esc(", ".join(cities))))
    body = render(HOME, tagline=esc(site["tagline"]), phone=esc(site["phone"]),
                  phone_href=esc(site["phone_href"]),
                  hero_fact_rows="\n        ".join(rows),
                  featured_cards="\n    ".join(card(p) for p in featured))
    org = {
        "@context": "https://schema.org",
        "@type": "RealEstateAgent",
        "name": site["site_name"],
        "url": site["domain"],
        "telephone": site["phone"],
        "email": site["email"],
        "areaServed": list(site["regions"].values()),
    }
    return shell(site, site["site_name"] + " | Apartments for Rent in Albany, NY & the Capital Region",
                 site["meta_description"], body, extra_head=jsonld(org), path="/")


# ----------------------------------------------------------------- listings
LISTINGS = """<main>
<div class="wrap">
  <p class="crumbs"><a href="/">Home</a> / Available apartments</p>
  <div style="margin-top:12px">
    <p class="kicker">Available now</p>
    <h1>Apartments you can apply for today</h1>
    <p class="lede" style="margin-top:16px">Every unit below is currently available. Own a building you'd live in yourself — <a href="/portfolio.html">see everything we own</a>, or just call and tell us what you need.</p>
  </div>

  <div class="filters">
    <div class="pillbar" data-role="region-bar" role="tablist" aria-label="Region">
      <span class="pill"></span>
      <button data-value="all" aria-pressed="true">All areas</button>
      {{region_buttons}}
    </div>
    <div class="pillbar" data-role="beds-bar" aria-label="Bedrooms">
      <span class="pill"></span>
      <button data-value="any" aria-pressed="true">Any</button>
      <button data-value="0">Studio</button>
      <button data-value="1">1 BR</button>
      <button data-value="2">2 BR</button>
      <button data-value="3">3+ BR</button>
    </div>
    <label class="search">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.8-3.8"/></svg>
      <input type="search" placeholder="Search by name or city" aria-label="Search properties">
    </label>
  </div>
  <p class="results-note" id="results-note" style="margin-top:-16px"></p>

  <div class="grid" id="listings-grid">
{{cards}}
  </div>

  <section style="padding-bottom:0">
    <div class="band" style="border-radius:14px;margin-top:96px">
      <div class="wrap" style="padding-top:48px;padding-bottom:48px">
        <h2>Don't see the right fit?</h2>
        <p>Units turn over all the time. Tell us what you need and we'll call you when something opens up.</p>
        <a class="btn btn-accent btn-big" href="/contact.html" style="margin-top:8px" data-magnetic>Join the interest list</a>
      </div>
    </div>
  </section>
</div>
</main>"""


def build_listings(site, props):
    available = [p for p in props if p["status"] == "now-leasing"]
    rbuttons = "\n      ".join(
        '<button data-value="{slug}">{label}</button>'.format(slug=slug, label=esc(label))
        for slug, label in site["regions"].items())
    body = render(LISTINGS, region_buttons=rbuttons,
                  cards="\n    ".join(card(p) for p in available))
    return shell(site, "Available Apartments | " + site["site_name"],
                 "Currently available rentals from " + site["site_name"] + " — Albany, the Capital Region, and beyond. Real availability, real rents, apply online.",
                 body, path="/listings.html")


# ----------------------------------------------------------------- portfolio (all properties)
PORTFOLIO = """<main>
<div class="wrap">
  <p class="crumbs"><a href="/">Home</a> / Our buildings</p>
  <div style="margin-top:12px">
    <p class="kicker">The portfolio</p>
    <h1>All properties</h1>
    <p class="lede" style="margin-top:16px">This is the whole portfolio — every building below is owned and managed by us, whether or not it has a vacancy today. <a href="/listings.html">See what's available right now →</a></p>
  </div>

  <div class="filters">
    <div class="pillbar" data-role="region-bar" role="tablist" aria-label="Region">
      <span class="pill"></span>
      <button data-value="all" aria-pressed="true">All areas</button>
      {{region_buttons}}
    </div>
    <label class="search">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.8-3.8"/></svg>
      <input type="search" placeholder="Search by name or city" aria-label="Search properties">
    </label>
  </div>
  <p class="results-note" id="results-note" style="margin-top:-16px"></p>

  <div class="grid" id="listings-grid">
{{cards}}
  </div>

  <section style="padding-bottom:0">
    <div class="band" style="border-radius:14px;margin-top:96px">
      <div class="wrap" style="padding-top:48px;padding-bottom:48px">
        <h2>Want first word when something opens?</h2>
        <p>Tenants on our interest list hear about units before they hit the listing sites. Tell us what you're looking for.</p>
        <div style="display:flex;gap:12px;flex-wrap:wrap;margin-top:8px">
          <a class="btn btn-accent btn-big" href="/contact.html" data-magnetic>Join the interest list</a>
          <a class="btn btn-ghost btn-big" href="/listings.html" style="border-color:#4A5260;color:var(--paper)" data-magnetic>See available apartments</a>
        </div>
      </div>
    </div>
  </section>
</div>
</main>"""


def build_portfolio(site, props):
    rbuttons = "\n      ".join(
        '<button data-value="{slug}">{label}</button>'.format(slug=slug, label=esc(label))
        for slug, label in site["regions"].items())
    body = render(PORTFOLIO, region_buttons=rbuttons,
                  cards="\n    ".join(card(p) for p in props))
    return shell(site, "Our Buildings | " + site["site_name"],
                 "The full " + site["site_name"] + " portfolio — every building we own and manage across Albany, the Capital Region, and beyond.",
                 body, path="/portfolio.html")


# ----------------------------------------------------------------- property page
PROPERTY = """<main>
<div class="wrap">
  <p class="crumbs"><a href="/">Home</a> / <a href="/listings.html">Apartments</a> / {{name}}</p>
  <div class="prop-head">
    <div style="flex:1;min-width:260px">
      <p class="kicker">{{region_label}}</p>
      <h1>{{name}}</h1>
      <p class="meta">{{address}}, {{city}}, {{state}} {{zip}} · {{neighborhood}}</p>
    </div>
    {{head_cta}}
  </div>

  <div class="specs">{{specs_html}}
  </div>

  <div class="gallery">
{{gallery_html}}
  </div>

  <div class="prop-grid">
    <div>
      <h2>Life at {{name}}</h2>
      {{description_html}}

      <h2 style="margin-top:48px">Amenities</h2>
      <ul class="amenities">
{{amenity_items}}
      </ul>

      <div class="map-note">Map coming with the live launch — for now, <a href="https://www.google.com/maps/search/?api=1&query={{maps_query}}" target="_blank" rel="noopener">open {{address}} in Google Maps</a>.</div>
    </div>

    <aside class="lead-card">
      {{price_line}}
      <p class="sub">{{available}}</p>
      {{primary_cta}}
      <a class="btn btn-ghost" href="{{phone_href}}" data-magnetic>Call {{phone}}</a>
      <a class="btn btn-ghost" href="mailto:{{email}}?subject=Inquiry%20about%20{{name_enc}}">Email us</a>
      <p class="alt">{{alt_note}}</p>
    </aside>
  </div>
</div>
</main>"""


def build_property(site, p):
    desc_html = "\n      ".join("<p>{}</p>".format(esc(s)) for s in p["description"].split("\n"))
    amenity_items = "\n        ".join("<li>{}</li>".format(esc(a)) for a in p["amenities"])

    # specs row - rent/units/pets only when known
    specs = ['<div><div class="k">Unit sizes</div><div class="v">{}</div></div>'.format(esc(bed_word(p)))]
    if p.get("rent_from"):
        rent_txt = money(p["rent_from"])
        if p.get("rent_to") and p["rent_to"] != p["rent_from"]:
            rent_txt += "–" + money(p["rent_to"])
        specs.append('<div><div class="k">Rent</div><div class="v">{}'
                     '<span style="font-size:14px;color:var(--muted)"> /mo</span></div></div>'.format(rent_txt))
    if p.get("units"):
        specs.append('<div><div class="k">Units</div><div class="v">{}</div></div>'.format(p["units"]))
    pets_txt = {True: "Welcome", False: "Not permitted"}.get(p.get("pets"), "Ask us")
    specs.append('<div><div class="k">Pets</div><div class="v">{}</div></div>'.format(pets_txt))
    specs.append('<div><div class="k">Status</div><div class="v">{}</div></div>'.format(
        "Now leasing" if p["status"] == "now-leasing" else "Waitlist"))
    specs_html = "\n    ".join(specs)

    # gallery - real photos if dropped in site/img/<slug>/, else styled placeholders
    phs = photos_for(p["slug"], 6)
    if phs:
        gallery_html = "\n    ".join(
            '<div class="photo photo-frame">'
            '<img src="/img/{}/{}" alt="{}" loading="lazy"></div>'.format(
                p["slug"], esc(f), esc(p["name"])) for f in phs)
    else:
        one = ('<div class="photo card photo" style="box-shadow:none">' + PH_ICON +
               '<span class="ph-sub">{}</span></div>')
        gallery_html = "\n    ".join(one.format(lbl) for lbl in
                                     ["Exterior photo coming soon", "Interior", "Interior"])

    # lead card - apply vs waitlist
    if p["status"] == "now-leasing":
        head_cta = ('<a class="btn btn-accent" href="{}" data-magnetic>Call about availability</a>'
                    ).format(esc(site["phone_href"]))
    else:
        head_cta = ('<a class="btn btn-accent" href="mailto:{}?subject=Waitlist%20-%20{}" data-magnetic>'
                    'Join the waitlist</a>').format(
                        esc(site["email"]), esc(p["name"]).replace(" ", "%20"))
    if p["status"] == "now-leasing":
        if p.get("rent_from"):
            price_line = ('<p class="price">{}{}<span style="font-size:15px;color:var(--muted)"> /month</span></p>'.format(
                money(p["rent_from"]), "–" + money(p["rent_to"]) if p.get("rent_to") and p["rent_to"] != p["rent_from"] else ""))
        else:
            price_line = ""
        primary_cta = ('<a class="btn btn-accent btn-big" href="{}" target="_blank" rel="noopener" data-magnetic>'
                       'Apply online</a>').format(esc(site["apply_url"]))
        alt_note = ("Applications are reviewed in the order they arrive. A $200 good-faith deposit is due with "
                    "the application and is applied to your security deposit.")
    else:
        price_line = '<p class="price" style="color:var(--ink)">Waitlist</p>'
        primary_cta = ('<a class="btn btn-accent btn-big" href="mailto:{}?subject=Waitlist%20-%20{}" data-magnetic>'
                       'Join the waitlist</a>').format(esc(site["email"]), esc(p["name"]).replace(" ", "%20"))
        alt_note = ("No units open here right now, but they turn over. Join the waitlist and you'll hear about "
                    "openings before they hit the listing sites.")

    body = render(PROPERTY,
                  name=esc(p["name"]), name_enc=esc(p["name"]).replace(" ", "%20"),
                  region_label=esc(site["regions"][p["region"]]),
                  address=esc(p["address"]), city=esc(p["city"]), state=esc(p["state"]), zip=esc(p["zip"]),
                  neighborhood=esc(p["neighborhood"]),
                  specs_html=specs_html, gallery_html=gallery_html,
                  head_cta=head_cta,
                  price_line=price_line, primary_cta=primary_cta, alt_note=alt_note,
                  available=esc(p["available"]),
                  description_html=desc_html, amenity_items=amenity_items,
                  maps_query=esc("{}, {}, {} {}".format(p["address"], p["city"], p["state"], p["zip"])).replace(" ", "+"),
                  slug=p["slug"], phone=esc(site["phone"]), phone_href=esc(site["phone_href"]),
                  email=esc(site["email"]))
    ld = {
        "@context": "https://schema.org",
        "@type": "ApartmentComplex",
        "name": p["name"],
        "url": site["domain"] + "/properties/" + p["slug"] + ".html",
        "streetAddress": p["address"],
        "addressLocality": p["city"],
        "addressRegion": p["state"],
        "postalCode": p["zip"],
        "numberOfAvailableAccommodationUnits": p.get("units"),
        "petsAllowed": p["pets"],
        "telephone": site["phone"],
        "description": p["description"][:300],
    }
    title = "{name} | {city}, {state} Apartments | {site}".format(
        name=esc(p["name"]), city=esc(p["city"]), state=esc(p["state"]), site=esc(site["site_name"]))
    desc = "{name} in {city}: {beds}{rent}. {avail}. Owned and managed by {site}.".format(
        name=p["name"], city=p["city"], beds=bed_word(p).lower(),
        rent=" from " + money(p["rent_from"]) + "/month" if p.get("rent_from") else "",
        avail=p["available"], site=site["site_name"])
    return shell(site, title, desc, body, extra_head=jsonld(ld),
                 path="/properties/{}.html".format(p["slug"]),
                 og_image=(site["domain"] + "/img/{}/{}".format(p["slug"], phs[0]) if phs else None))


# ----------------------------------------------------------------- about
ABOUT = """<main>
<div class="wrap narrow" style="padding-top:48px">
  <p class="crumbs" style="padding-top:0"><a href="/">Home</a> / About</p>
  <p class="kicker" style="margin-top:24px">Who we are</p>
  <h1>Owned by a family, not a fund</h1>
  {{about_body}}
  <hr class="hairline" style="margin:48px 0">
  <h2>What we promise</h2>
  <p>Every building we own gets the same treatment: safe, clean, working, and fairly priced. If something breaks, it gets fixed by someone we know by name. If rent is due, it's the number you were quoted. We've kept tenants for decades on that basis, and we intend to keep it that way.</p>
  <p style="margin-top:32px"><a class="btn btn-accent" href="/listings.html" data-magnetic>See our apartments</a></p>
</div>
</main>"""


def build_about(site):
    about_body = """
  <p class="lede">{site} is a family-owned real-estate company renting apartments across Albany and the Capital Region.</p>
  <p>We got into this the way most owners do: one building, one repair at a time. Today the portfolio spans Center Square, Washington Park, downtown, Pine Hills and Delmar, but the idea hasn't changed. The person who owns the building is the person you call. The rent you're quoted is the rent you pay. And a building that's taken care of takes care of the people living in it.</p>
  <p>This site lists every building we own and manage. If you don't see something available today, reach out anyway — we keep a short waitlist and our tenants' friends tend to get first word.</p>""".format(
        site=esc(site["site_name"]),
        regions="the Capital Region, South Carolina, and Florida")
    body = render(ABOUT, about_body=about_body)
    return shell(site, "About | " + site["site_name"],
                 "Meet " + site["site_name"] + " — a family-owned real estate company renting apartments across Albany and the Capital Region.",
                 body, path="/about.html")


# ----------------------------------------------------------------- contact
CONTACT = """<main>
<div class="wrap">
  <p class="crumbs" style="padding-top:48px"><a href="/">Home</a> / Contact</p>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:64px;align-items:start;margin-top:24px" class="contact-grid">
    <div>
      <p class="kicker">Get in touch</p>
      <h1>We'd rather talk</h1>
      <p class="lede" style="margin-top:16px">Call, email, or send the form — whichever's easiest. We answer fast, usually the same day.</p>
      <p style="margin-top:32px;font-size:15px;color:var(--muted);margin-bottom:6px">Call or text</p>
      <p style="font-family:var(--serif);font-size:28px;margin:0"><a href="{{phone_href}}" style="color:var(--ink);text-decoration:none">{{phone}}</a></p>
      <p style="margin-top:24px;font-size:15px;color:var(--muted);margin-bottom:6px">Email</p>
      <p style="font-family:var(--serif);font-size:22px;margin:0"><a href="mailto:{{email}}">{{email}}</a></p>

      <p style="margin-top:24px;font-size:15px;color:var(--muted);margin-bottom:6px">Office</p>
      <p style="font-family:var(--serif);font-size:22px;margin:0">{{office_address}}</p>
      <p style="color:var(--muted);font-size:15px;margin:6px 0 0">{{office_hours}} · <a href="{{office_map}}" target="_blank" rel="noopener">map</a></p>

      <hr class="hairline" style="margin:40px 0">
      <h2 style="font-size:24px">How applying works</h2>
      <ol style="color:var(--muted);line-height:1.9;padding-left:20px">
        <li>See a unit you like? Call or send the form — no fee to ask questions.</li>
        <li>We'll schedule a walkthrough, in person or by video.</li>
        <li>Apply online through our secure portal — it takes about 15 minutes and includes a $200 good-faith deposit that's applied to your security deposit.</li>
        <li>Approved? Sign and pick a move-in date. That's it.</li>
      </ol>
    </div>
    <div>
      <form id="inquiry-form" class="card" style="padding:32px;box-shadow:var(--shadow)" method="POST" data-netlify="true" netlify-honeypot="bot-field" name="inquiry">
        <p style="display:none"><label>Leave this field empty: <input name="bot-field"></label></p>
        <h3 style="margin-bottom:4px">Send us a message</h3>
        <p style="color:var(--muted);font-size:15px;margin-top:0">Tell us the unit, the size, or just your budget — we'll figure out the rest.</p>
        <div class="form-grid">
          <div class="field"><label for="f-name">Name</label><input id="f-name" name="name" type="text" required autocomplete="name"></div>
          <div class="field"><label for="f-email">Email</label><input id="f-email" name="email" type="email" required autocomplete="email"></div>
          <div class="field"><label for="f-phone">Phone</label><input id="f-phone" name="phone" type="tel" autocomplete="tel"></div>
          <div class="field"><label for="f-property">Property</label>
            <select id="f-property" name="property">
              <option value="">Not sure yet</option>
{{property_options}}
            </select>
          </div>
          <div class="field full"><label for="f-message">What are you looking for?</label>
            <textarea id="f-message" name="message" placeholder="e.g. 2 bedroom near Washington Park, moving in March…"></textarea>
          </div>
        </div>
        <button class="btn btn-accent btn-big btn-progress" type="submit" style="width:100%" data-magnetic>
          <span class="fill"></span><span class="label">Send message</span>
        </button>
        <div class="form-status" role="status"></div>
      </form>
    </div>
  </div>
</div>
<style>@media (max-width:860px){.contact-grid{grid-template-columns:1fr!important;gap:40px!important}}</style>
</main>"""


def build_contact(site, props):
    opts = "\n              ".join("<option>{}</option>".format(esc(p["name"])) for p in props)
    office_map = "https://www.google.com/maps/search/?api=1&query=" + esc(site.get("office_address", "").replace(" ", "+"))
    body = render(CONTACT, phone=esc(site["phone"]), phone_href=esc(site["phone_href"]),
                  email=esc(site["email"]), property_options=opts,
                  office_address=esc(site.get("office_address", "")),
                  office_hours=esc(site.get("office_hours", "")),
                  office_map=office_map)
    return shell(site, "Contact | " + site["site_name"],
                 "Call, text, email, or send a message to " + site["site_name"] + ". We answer fast — usually the same day.",
                 body, path="/contact.html")


# ----------------------------------------------------------------- review page
REVIEW = """<main>
<div class="wrap narrow" style="padding-top:48px">
  <p class="crumbs" style="padding-top:0"><a href="/">Home</a> / Review us</p>
  <p class="kicker" style="margin-top:24px">Reviews</p>
  <h1>Tell the Capital Region how it's going</h1>
  <p class="lede" style="margin-top:16px">We're a small, family-owned operation. Reviews are how neighbors find us — and how we keep ourselves honest. It takes about thirty seconds.</p>
  {{review_cta}}
  <hr class="hairline" style="margin:48px 0">
  <div class="features" style="grid-template-columns:repeat(3,1fr);margin-top:0">
    <div style="border-top:1px solid var(--line-strong);padding-top:20px">
      <h3 style="font-size:18px">How it works</h3>
      <p style="color:var(--muted);font-size:15px">Tap the button, sign into Google, pick your stars and write a sentence. Good or bad, we read every single one.</p>
    </div>
    <div style="border-top:1px solid var(--line-strong);padding-top:20px">
      <h3 style="font-size:18px">Something broken instead?</h3>
      <p style="color:var(--muted);font-size:15px">If there's a problem in your apartment, don't wait for a review — call <a href="{{phone_href}}">{{phone}}</a> or file it in the <a href="/residents.html">resident portal</a> so it actually gets fixed.</p>
    </div>
    <div style="border-top:1px solid var(--line-strong);padding-top:20px">
      <h3 style="font-size:18px">Current residents</h3>
      <p style="color:var(--muted);font-size:15px">Thank you for making these buildings what they are. The people who've stayed with us for years are the whole story.</p>
    </div>
  </div>
</div>
</main>"""


def build_review(site):
    if site.get("review_url"):
        cta = ('<p style="margin-top:32px"><a class="btn btn-accent btn-big" href="'
               + esc(site["review_url"]) + '" target="_blank" rel="noopener" data-magnetic>'
               'Leave a Google review</a></p>')
    else:
        cta = ('<p class="lede" style="margin-top:32px">Our Google review page goes live with the '
               'new website — check back soon. Until then, call the office with any feedback.</p>')
    body = render(REVIEW, review_cta=cta, phone=esc(site["phone"]), phone_href=esc(site["phone_href"]))
    return shell(site, "Leave a Review | " + site["site_name"],
                 "Leave a Google review for " + site["site_name"] + " — thirty seconds, and it means everything to a small local landlord.",
                 body, path="/review.html")


# ----------------------------------------------------------------- residents
RESIDENTS = """<main>
<div class="wrap narrow" style="padding-top:48px">
  <p class="crumbs" style="padding-top:0"><a href="/">Home</a> / Residents</p>
  <p class="kicker" style="margin-top:24px">Current residents</p>
  <h1>Pay rent, request repairs, stay in the loop</h1>
  <p class="lede" style="margin-top:16px">Everything for your tenancy lives in one secure portal: rent payments, maintenance requests, lease documents, and payment history.</p>
  <p style="margin-top:32px">
    <a class="btn btn-accent btn-big" href="{{portal_url}}" target="_blank" rel="noopener" data-magnetic>Sign in to the resident portal</a>
  </p>

  <hr class="hairline" style="margin:48px 0">

  <div class="features" style="grid-template-columns:repeat(3,1fr);margin-top:0">
    <div style="border-top:1px solid var(--line-strong);padding-top:20px">
      <h3 style="font-size:18px">Paying rent</h3>
      <p style="color:var(--muted);font-size:15px">Pay by ACH or card in the portal, or by mail/in person at the office: {{parent}}, 1 Rapp Road, Albany, NY 12203. Payments post the same day in the portal.</p>
    </div>
    <div style="border-top:1px solid var(--line-strong);padding-top:20px">
      <h3 style="font-size:18px">Maintenance requests</h3>
      <p style="color:var(--muted);font-size:15px">Submit requests in the portal so they're logged and tracked — or call the office at <a href="{{phone_href}}">{{phone}}</a> for anything urgent. Emergencies (no heat, no water, active leak) always call first.</p>
    </div>
    <div style="border-top:1px solid var(--line-strong);padding-top:20px">
      <h3 style="font-size:18px">First time signing in?</h3>
      <p style="color:var(--muted);font-size:15px">Your invite comes from the portal by email after move-in. Didn't get it? Call the office and we'll resend it in a minute.</p>
    </div>
  </div>
  <p style="text-align:center;margin-top:48px;font-size:17px">Happy in your home? <a href="/review.html"><b>Leave us a review</b></a> — thirty seconds, and it means a lot to a small local landlord.</p>
</div>
</main>"""


def build_residents(site):
    body = render(RESIDENTS, portal_url=esc(site["resident_portal_url"]),
                  phone=esc(site["phone"]), phone_href=esc(site["phone_href"]),
                  parent=esc(site["parent_company"]))
    return shell(site, "Resident Portal | " + site["site_name"],
                 "Pay rent, submit maintenance requests, and access lease documents in the " + site["site_name"] + " resident portal.",
                 body, path="/residents.html")


# ----------------------------------------------------------------- faq
FAQ = """<main>
<div class="wrap narrow" style="padding-top:48px">
  <p class="crumbs" style="padding-top:0"><a href="/">Home</a> / FAQ</p>
  <p class="kicker" style="margin-top:24px">Good questions</p>
  <h1>Renting from us, answered</h1>
  <p class="lede" style="margin-top:16px">The things every renter asks before they apply. If yours isn't here, <a href="/contact.html">ask us directly</a> — a real person answers.</p>
  <div class="faq-list">
{{faq_items}}
  </div>
</div>
</main>"""


FAQ_DATA = [
    ("How do I apply for an apartment?",
     "Every available listing has an Apply button that opens our secure online application. It takes about 15 minutes. A $200 good-faith deposit is due with the application and is applied to your security deposit. Applications are reviewed in the order they arrive."),
    ("How long does approval take?",
     "Usually a few days once your application is complete — references, employment, and rental history are verified. You'll hear from us either way; we don't leave people guessing."),
    ("What are the lease terms?",
     "Twelve months is standard. Some buildings allow other lengths for an adjusted rate — ask about the specific unit."),
    ("Are pets allowed?",
     "Cats and dogs are welcome at most of our buildings — up to two per apartment. Pet fees vary by unit, so call the office and we'll give you the exact numbers before you apply."),
    ("What about utilities?",
     "It varies by building: some of our apartments include heat and hot water, others put those in the tenant's name. We'll tell you exactly what's included at the showing — no surprises after you sign."),
    ("Is parking available?",
     "Several buildings have off-street parking for a monthly fee. Ask about the specific property and we'll tell you what's available and what it costs."),
    ("Do you require renters insurance?",
     "Yes — a standard renters insurance policy is required at move-in. It's inexpensive (usually ten to twenty dollars a month) and protects both of us."),
    ("What is the security deposit?",
     "Deposits are typically one month's rent, and your $200 application deposit goes toward it. The exact amount is confirmed when your application is approved."),
    ("I'm a current resident — how do I pay rent or request a repair?",
     "Everything lives in the resident portal: rent payments by ACH or card, maintenance requests, and lease documents. Use the Pay rent button at the top of this site, or see the Residents page."),
]


def build_faq(site):
    items = []
    ld_qa = []
    for q, a in FAQ_DATA:
        items.append('<div class="faq-item"><h3>{}</h3><p>{}</p></div>'.format(esc(q), esc(a)))
        ld_qa.append({"@type": "Question", "name": q,
                      "acceptedAnswer": {"@type": "Answer", "text": a}})
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": ld_qa}
    body = render(FAQ, faq_items="\n    ".join(items))
    return shell(site, "Renter FAQ | " + site["site_name"],
                 "Applying, leases, pets, utilities, parking, deposits, and rent payments — the questions renters ask " + site["site_name"] + ", answered plainly.",
                 body, extra_head=jsonld(ld), path="/faq.html")


# ----------------------------------------------------------------- privacy & terms
PRIVACY = """<main>
<div class="wrap narrow" style="padding-top:48px">
  <p class="crumbs" style="padding-top:0"><a href="/">Home</a> / Privacy</p>
  <p class="kicker" style="margin-top:24px">Privacy</p>
  <h1>Privacy policy</h1>
  <p class="lede" style="margin-top:16px">Last updated December 25, 2026.</p>
  <p>This site collects only what you type into our contact and application forms: your name, email, phone number, and message. We use it to answer your inquiry and nothing else.</p>
  <p>We do not sell, rent, or share your information with anyone for marketing. Form submissions are processed by our hosting provider strictly to deliver them to us, and application details are handled through our property-management software under its own terms.</p>
  <p>We keep inquiry messages only as long as needed to respond, and you can ask us to delete yours at any time by emailing {{email}}.</p>
  <p>Questions about this policy: {{email}} or {{phone}}.</p>
</div>
</main>"""


def build_privacy(site):
    body = render(PRIVACY, email=esc(site["email"]), phone=esc(site["phone"]))
    return shell(site, "Privacy Policy | " + site["site_name"],
                 "How " + site["site_name"] + " handles the information you send us — short version: we answer you, and nobody else gets it.",
                 body, path="/privacy.html")


TERMS = """<main>
<div class="wrap narrow" style="padding-top:48px">
  <p class="crumbs" style="padding-top:0"><a href="/">Home</a> / Terms</p>
  <p class="kicker" style="margin-top:24px">Terms</p>
  <h1>Terms of use</h1>
  <p class="lede" style="margin-top:16px">Last updated December 25, 2026.</p>
  <p>This website is informational. Listings, rents, and availability change, and nothing here is an offer to rent or a guarantee of terms. Every tenancy depends on an approved application and a signed lease.</p>
  <p>Applications are accepted and reviewed in the order received and are subject to verification of the information provided.</p>
  <p>We rent in accordance with fair housing law. We do not discriminate on the basis of race, color, religion, national origin, sex, familial status, disability, or any other protected class.</p>
  <p>Use of the resident portal and online application is also governed by the terms of the software provider that runs them.</p>
</div>
</main>"""


def build_terms(site):
    body = render(TERMS)
    return shell(site, "Terms of Use | " + site["site_name"],
                 "The terms that apply to the " + site["site_name"] + " website.",
                 body, path="/terms.html")


# ----------------------------------------------------------------- 404
NOT_FOUND = """<main>
<div class="wrap narrow" style="padding-top:48px;text-align:center;padding-bottom:96px">
  <p class="kicker">Lost keys</p>
  <h1>That page doesn't exist</h1>
  <p class="lede" style="margin:16px auto 0">Wrong door — but the building's fine. Try one of these instead:</p>
  <p style="margin-top:32px;display:flex;gap:12px;justify-content:center;flex-wrap:wrap">
    <a class="btn btn-accent" href="/listings.html">Available apartments</a>
    <a class="btn btn-ghost" href="/portfolio.html">All our buildings</a>
    <a class="btn btn-ghost" href="/">Home</a>
  </p>
</div>
</main>"""


def build_404(site):
    body = render(NOT_FOUND)
    return shell(site, "Page Not Found | " + site["site_name"],
                 "That page doesn't exist.",
                 body, extra_head='<meta name="robots" content="noindex">', path="/404.html")


# ----------------------------------------------------------------- sitemap etc.
def build_sitemap(site, props):
    urls = [site["domain"] + "/", site["domain"] + "/listings.html",
            site["domain"] + "/portfolio.html",
            site["domain"] + "/about.html", site["domain"] + "/contact.html",
            site["domain"] + "/residents.html", site["domain"] + "/review.html",
            site["domain"] + "/faq.html", site["domain"] + "/privacy.html",
            site["domain"] + "/terms.html"]
    urls += [site["domain"] + "/properties/" + p["slug"] + ".html" for p in props]
    items = "\n".join(
        "  <url><loc>{}</loc><changefreq>weekly</changefreq></url>".format(u) for u in urls)
    return "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<urlset xmlns=\"http://www.sitemaps.org/schemas/sitemap/0.9\">\n{}\n</urlset>\n".format(items)


def main():
    site, props = load()
    os.makedirs(os.path.join(OUT, "properties"), exist_ok=True)

    # remove stale property pages whose slug is no longer in the data
    current = {p["slug"] + ".html" for p in props}
    pdir = os.path.join(OUT, "properties")
    for fname in os.listdir(pdir):
        if fname.endswith(".html") and fname not in current:
            os.remove(os.path.join(pdir, fname))
            print("removed stale properties/" + fname)

    pages = {
        "index.html": build_home(site, props),
        "listings.html": build_listings(site, props),
        "portfolio.html": build_portfolio(site, props),
        "about.html": build_about(site),
        "contact.html": build_contact(site, props),
        "residents.html": build_residents(site),
        "review.html": build_review(site),
        "faq.html": build_faq(site),
        "privacy.html": build_privacy(site),
        "terms.html": build_terms(site),
        "404.html": build_404(site),
        "sitemap.xml": build_sitemap(site, props),
        "robots.txt": "User-agent: *\nAllow: /\nSitemap: " + site["domain"] + "/sitemap.xml\n",
    }
    for fname, content in pages.items():
        with open(os.path.join(OUT, fname), "w", encoding="utf-8") as f:
            f.write(content)
        print("wrote", fname)

    for p in props:
        path = os.path.join(OUT, "properties", p["slug"] + ".html")
        with open(path, "w", encoding="utf-8") as f:
            f.write(build_property(site, p))
        print("wrote properties/" + p["slug"] + ".html")

    print("\nBuilt {} properties, {} pages total.".format(len(props), len(pages) + len(props)))


if __name__ == "__main__":
    main()
