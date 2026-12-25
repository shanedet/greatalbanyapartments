# greatalbanyapartments.com

Website for Great Albany Apartments (sample data — not yet launched).

## How it works

- `data/site.json` — brand name, parent company, phone, email, regions. Edit this, never the HTML.
- `data/listings.json` — the portfolio. One object per property. Add a new property = add an object, run the build, done.
- `build.py` — reads both files and generates every page into `site/`. Run: `python build.py`
- `site/` — the generated site. **Do not hand-edit files here; they get overwritten.** The only hand-written files are `site/assets/site.css` and `site/assets/site.js`.

## Rebuild after any data change

```
cd C:\Users\Shane\Projects\greatalbanyapartments
python build.py
```

## Preview locally

```
cd site
python -m http.server 8123
```
then open http://localhost:8123 (root-relative paths need the server; opening files directly breaks them).

## Launch checklist (what's needed from the owner)

1. Real data in `data/site.json`: parent company name, real phone, email.
2. Real portfolio in `data/listings.json` (replace all 4 sample properties).
3. Real photos: drop into `site/img/<property-slug>/` (then wire the gallery — build.py has the placeholder markup to replace).
4. Hosting: create a free Netlify account, drag the `site/` folder in. Netlify also handles the contact form (`data-netlify` is already on it) — submissions appear in the Netlify dashboard and can be forwarded to his email.
5. DNS: at Register.com (current registrar), point the domain at the host — for Netlify, add the domain in the dashboard and set the A record / CNAME they show. MX stays untouched so his existing webmail keeps working until he's ready to move to Google Workspace or M365.
6. After launch: Google Search Console (verify + submit sitemap.xml), Google Business Profile.

## Notes

- Sample phone (518) 555-0134 and all four properties are placeholders.
- SEO: every page has meta description, title, and JSON-LD structured data (RealEstateAgent on home, ApartmentComplex per property). Sitemap + robots.txt are generated.
- Cross-listing plan: this site is the source of truth; syndicate outward (Zillow network via one posting; apartments.com via a syndication service like RentLinx). Research current best path when listings data is real.
