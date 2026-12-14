# yunseo-guides — three long reads for one-person businesses

Three English articles on the money maths of running a one-person business, each as a
standalone HTML page and as the Markdown source it was built from.

| Article | Words | Subject |
|---|---|---|
| `01-etsy-shopify-real-profit-guide` | 2,985 | What is actually left from a $46 order, four ways: Etsy organic, Etsy + ads, Etsy Offsite Ads, Shopify Basic — including refunds and why the famous "6.5% fee" only holds at higher order values |
| `02-freelance-scope-creep-pricing-guide` | 2,746 | Markup vs margin, a 15% scope buffer, and the "six free hours" that quietly turn a 30% margin into 20.5%; plus EU/UK/US late-payment interest for 2026 |
| `03-solopreneur-cash-runway-guide` | 3,186 | Cash runway when revenue drops 20, 50, 70 or 100%: why $18,000 is 12 months at today's revenue and 2.2 months at zero, and what each lever buys back |

`index.html` is the list page. Each article is a single HTML file (CSS inline, no script, no
webfont, no analytics) with its charts in `images/`, so the folder can be dropped on any
static host.

Every number in the articles is recalculated from a formula written in the text, and each
figure in the charts comes from the same formula — the commission and refund rates, the
Offsite Ads cap, the EU late-payment rates and the runway model are stated with their
source and date.

## Files

```
index.html                      list page
01… .html / .md                 article, HTML for hosting, MD for Medium / dev.to
02… .html / .md
03… .html / .md
images/01-same-order-four-ways.png            1600×960
images/02-markup-margin-and-the-six-hour-favor.png  1792×896
images/03-cash-runway-scenarios.png           1792×912
robots.txt, sitemap.xml         indexing
tests/check_articles.py         portable checks (stdlib only)
```

The `.md` files keep their front matter (`title`, `description`, `tags`) and paste straight
into dev.to; on Medium, paste the body and re-upload the three charts. Internal cross-links
between the articles are relative, so they work on any host.

## Run, check, deploy

```bash
open index.html                       # local preview
python3 tests/check_articles.py       # structure, isolation, links, md/html parity
python3 -m http.server 8000           # serve locally
```

`tests/check_articles.py` checks each article for: no external request (`<link>`,
`<script src>`, `@import`, `url(http…)`, `<iframe>`), exactly one `<h1>`, title and
description meta, every `<img>` has `alt` + `width` + `height` and a file that exists,
every relative link resolves, and that the `$` amounts in the HTML match the Markdown
source. Standard library only.

Deploy: GitHub Pages (`main` / root) or Cloudflare Pages with no build step.

**If the host changes**, update the four `<loc>` entries in `sitemap.xml`, the `Sitemap:`
line in `robots.txt`, and the canonical/`og:url` tags in the four HTML files. They currently
point at the Netlify host this was first published on.

## Notes and limits

- Fee rules are US-centric and labelled as such in the text; other countries differ.
- The return-rate figures are the NRF 2025 release, cited with that year in the sentence.
- The contract wording in article 2 is a plain one-page summary, not legal advice — the
  text says so.
- Article 3 models one product mix and one average month. Taxes and seasonality are
  excluded on purpose, and the text says that too.
- Mobile widths below 640 px were not screenshot-tested; wide tables scroll horizontally
  inside a wrapper.

## License

Creative Commons Attribution 4.0 International (CC BY 4.0) — Copyright (c) 2026 Yunseo.
See `LICENSE`. The charts were generated with Matplotlib
from the same numbers the articles state.
