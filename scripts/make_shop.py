"""Generate the bilingual Shop pages (docs/shop/index.html + docs/bg/shop/index.html).

The Shop page lists where to buy the FunPrint MX06 / FunPrint Mini (58 mm BLE
thermal printer) and is the only place that carries partner/affiliate links.

To earn from referrals, fill in the AFFILIATE dict below and re-run:

    python scripts/make_shop.py

    amazon_tag        Amazon Associates tracking id, e.g. "vladi500k-20"   -> &tag=...
    flipkart_affid    Flipkart affiliate tracking id                     -> ?affid=...
    ebay_campid       eBay Partner Network campaign id                   -> &campid=...
    aliexpress_link   full AliExpress portals link (s.click.aliexpress.com/e/_XXXX)

Links without a configured id stay plain product/search URLs, so the page works
before any programme is set up. Affiliate links always get rel="sponsored
noopener nofollow" and the page shows an affiliate disclosure.

Usage: python scripts/make_shop.py
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
SITE = "https://vladi500k.github.io/FunPrint/"

# --- partner / affiliate configuration (fill in, then re-run this script) -----
AFFILIATE = {
    # Values come from environment variables when set (GitHub Actions uses repo Variables
    # AMAZON_TAG, AMAZON_DE_TAG, FLIPKART_AFFID, EBAY_CAMPID, ALIEXPRESS_LINK), so the
    # shop pages can be regenerated without editing this file. See AFFILIATE_CHECKLIST.md.
    "amazon_tag": os.environ.get("AMAZON_TAG", ""),            # Amazon.com, e.g. "vladi500k-20"
    "amazon_de_tag": os.environ.get("AMAZON_DE_TAG", ""),      # Amazon.de (EU), e.g. "vladi500k-21"
    "flipkart_affid": os.environ.get("FLIPKART_AFFID", ""),    # Flipkart affiliate id (affid)
    "ebay_campid": os.environ.get("EBAY_CAMPID", ""),          # eBay Partner Network campaign id
    "aliexpress_link": os.environ.get("ALIEXPRESS_LINK", ""),  # https://s.click.aliexpress.com/e/_XXXX
}

STORES = [
    {
        "id": "flipkart",
        "name": "Flipkart (India)",
        "url": "https://www.flipkart.com/milestone-mx06-58mm-receipt-label-thermal-bluetooth-printer-5pcs-roll/p/itm494d199c815c8",
        "en": "Milestone MX06 58mm Receipt + Label Thermal Bluetooth Printer + 5pcs Roll - "
              "seller MilestonePrinters, 203 dpi, 1000 mAh battery, auto cutter. "
              "This is the listing the project's reference photos come from.",
        "bg": "Milestone MX06 58mm Receipt + Label Thermal Bluetooth Printer + 5pcs Roll - "
              "продавач MilestonePrinters, 203 dpi, 1000 mAh батерия, автоматичен нож. "
              "От тази обява са референтните снимки на проекта.",
        "btn_en": "Check price on Flipkart",
        "btn_bg": "Виж цената във Flipkart",
    },
    {
        "id": "amazon",
        "name": "Amazon",
        "url": "https://www.amazon.com/s?k=MX06+58mm+thermal+printer",
        "en": "Search \"MX06 58mm thermal printer\" - several sellers ship the same class of "
              "58 mm BLE printer (384 dots). Check the listing for Bluetooth LE, not SPP.",
        "bg": "Търсене \"MX06 58mm thermal printer\" - няколко продавача предлагат същия клас "
              "58 mm BLE принтер (384 точки). Гледай за Bluetooth LE, не SPP.",
        "btn_en": "Search on Amazon",
        "btn_bg": "Търси в Amazon",
    },
    {
        "id": "amazon_de",
        "name": "Amazon (EU)",
        "url": "https://www.amazon.de/s?k=MX06+58mm+thermal+printer",
        "en": "Amazon.de search for \"MX06 58mm thermal printer\" - for buyers in the EU "
              "(fast shipping, no customs). Also available on amazon.co.uk, .fr, .it, .es.",
        "bg": "Търсене в Amazon.de за \"MX06 58mm thermal printer\" - за купувачи в ЕС "
              "(бърза доставка, без мито). Има го и в amazon.co.uk, .fr, .it, .es.",
        "btn_en": "Search on Amazon.de",
        "btn_bg": "Търси в Amazon.de",
    },
    {
        "id": "aliexpress",
        "name": "AliExpress",
        "url": "https://www.aliexpress.com/w/wholesale-MX06-58mm-thermal-printer.html",
        "en": "Search \"MX06 58mm thermal printer\" - the usual source for 58 mm \"cat printers\". "
              "Cheapest, but check the BLE service UUID before buying.",
        "bg": "Търсене \"MX06 58mm thermal printer\" - обичайният източник на 58 mm \"cat printer\". "
              "Най-евтино, но провери BLE service UUID преди покупка.",
        "btn_en": "Search on AliExpress",
        "btn_bg": "Търси в AliExpress",
    },
    {
        "id": "ebay",
        "name": "eBay",
        "url": "https://www.ebay.com/sch/i.html?_nkw=MX06+58mm+thermal+printer",
        "en": "Search \"MX06 58mm thermal printer\" - new and used units, often the fastest "
              "delivery outside Asia.",
        "bg": "Търсене \"MX06 58mm thermal printer\" - нови и употребявани, често най-бърза "
              "доставка извън Азия.",
        "btn_en": "Search on eBay",
        "btn_bg": "Търси в eBay",
    },
]

TEXT = {
    "en": {
        "lang": "en",
        "alt": "bg/shop/",
        "alt_lang": "Български",
        "title": "Shop - buy the FunPrint MX06 / FunPrint Mini 58 mm BLE thermal printer",
        "desc": "Where to buy the FunPrint MX06 / FunPrint Mini 58 mm Bluetooth LE thermal printer that "
                "FunPrintBridge is built for: marketplace listings, what to check before buying and the "
                "affiliate disclosure.",
        "nav": [("How it works", "../#how"), ("Install", "../#install"), ("FAQ", "../#faq"),
                ("Shop", "./"), ("GitHub", "https://github.com/vladi500k/FunPrint")],
        "h1": "Shop <em>the printer</em> FunPrintBridge is built for",
        "lead": "The bridge is built and tested on the FunPrint MX06 (also sold as FunPrint Mini): "
                "58 mm paper, 384 dots, Bluetooth LE. Below are marketplace listings and searches - "
                "pick the one that ships to you.",
        "stores_h": "Where to buy",
        "stores_sub": "Listings and searches for the 58 mm BLE thermal printer (\"cat printer\" class).",
        "check_h": "Check before you buy",
        "check_items": [
            "58 mm thermal paper, 384 dots / 203 dpi, 1-bit",
            "Bluetooth LE: service <code>0000ae30-...</code>, write <code>0000ae01-...</code>, notify <code>0000ae02-...</code>",
            "Protocol <code>0x51 0x78</code> (cat-printer class frames with CRC8)",
            "Bluetooth <strong>LE</strong>, not Bluetooth Classic SPP - Windows needs BLE",
            "After it arrives: <code>python tests\\test_print.py --connect-only</code>",
        ],
        "photos_captions": [
            "What you get: the MX06 printer, 5 rolls of 57 mm thermal paper and a USB cable.",
            "The same device the vendor app talks to - FunPrintBridge replaces the phone app on Windows.",
            "Compact size: 57 mm roll, thermal head and built-in cutter.",
        ],
        "disc_h": "Affiliate disclosure",
        "disc": "Some links on this page may be partner / affiliate links. If you buy through them, the "
                "FunPrintBridge project may receive a small commission - the price you pay does not change "
                "and nothing about the software depends on it. FunPrintBridge stays free (MIT) either way. "
                "Consider it buying the printer a roll of paper: it cannot count money, but it can print "
                "a receipt for your generosity.",
        "back": "Back to the main page",
        "other": "Other 58 mm \"cat printer\" clones",
        "other_text": "Any printer that exposes BLE service <code>0000ae30-...</code> and the "
                      "<code>0x51 0x78</code> protocol should work too - check with "
                      "<code>python tests\\test_print.py --connect-only</code>.",
        "foot": "FunPrintBridge - MIT license",
    },
    "bg": {
        "lang": "bg",
        "alt": "../shop/",
        "alt_lang": "English",
        "title": "Магазин - купи FunPrint MX06 / FunPrint Mini 58 mm BLE термопринтер",
        "desc": "Откъде да се купи FunPrint MX06 / FunPrint Mini 58 mm Bluetooth LE термопринтерът, "
                "за който е направен FunPrintBridge: обяви, какво да провериш преди покупка и "
                "информация за партньорските линкове.",
        "nav": [("Как работи", "../#how"), ("Инсталация", "../#install"), ("Въпроси", "../#faq"),
                ("Магазин", "./"), ("GitHub", "https://github.com/vladi500k/FunPrint")],
        "h1": "Магазин: <em>принтерът</em>, за който е направен FunPrintBridge",
        "lead": "Мостът е разработен и тестван на FunPrint MX06 (продаван и като FunPrint Mini): "
                "58 mm хартия, 384 точки, Bluetooth LE. По-долу има обяви и търсения - избери това, "
                "което доставя до теб.",
        "stores_h": "Откъде да се купи",
        "stores_sub": "Обяви и търсения за 58 mm BLE термопринтера (клас \"cat printer\").",
        "check_h": "Провери преди покупка",
        "check_items": [
            "58 mm термо хартия, 384 точки / 203 dpi, 1-bit",
            "Bluetooth LE: service <code>0000ae30-...</code>, write <code>0000ae01-...</code>, notify <code>0000ae02-...</code>",
            "Протокол <code>0x51 0x78</code> (cat-printer кадри с CRC8)",
            "Bluetooth <strong>LE</strong>, не Bluetooth Classic SPP - Windows иска BLE",
            "След като пристигне: <code>python tests\\test_print.py --connect-only</code>",
        ],
        "photos_captions": [
            "Какво има в кутията: принтерът MX06, 5 ролки 57 mm термо хартия и USB кабел.",
            "Същото устройство, с което говори приложението на производителя - FunPrintBridge заменя телефона на Windows.",
            "Компактни размери: 57 mm ролка, термоглава и вграден нож.",
        ],
        "disc_h": "Партньорски линкове (affiliate)",
        "disc": "Част от линковете на тази страница може да са партньорски. Ако купиш през тях, "
                "проектът FunPrintBridge може да получи малка комисиона - цената за теб не се променя и "
                "софтуерът не зависи от това. FunPrintBridge остава безплатен (MIT) така или иначе. "
                "Приеми го като една ролка хартия за принтера: той не умее да брои пари, но умее да "
                "отпечата бележка за твоята щедрост.",
        "back": "Обратно към основната страница",
        "other": "Други 58 mm \"cat printer\" клонинги",
        "other_text": "Всеки принтер с BLE service <code>0000ae30-...</code> и протокол "
                      "<code>0x51 0x78</code> би трябвало да работи - провери с "
                      "<code>python tests\\test_print.py --connect-only</code>.",
        "foot": "FunPrintBridge - MIT лиценз",
    },
}

IMAGES = [
    ("mx06-shop-4.jpg", "800", "739"),
    ("mx06-shop-1.jpg", "800", "787"),
    ("mx06-shop-2.jpg", "800", "738"),
]


def store_url(store):
    """Return (url, is_affiliate). Appends the configured tracking id when present."""
    url = store["url"]
    sep = "&" if "?" in url else "?"
    sid = store["id"]
    if sid in ("amazon", "amazon_de"):
        tag = AFFILIATE["amazon_tag"] if sid == "amazon" else AFFILIATE["amazon_de_tag"]
        if tag:
            return url + sep + "tag=" + tag, True
    if sid == "flipkart" and AFFILIATE["flipkart_affid"]:
        return url + sep + "affid=" + AFFILIATE["flipkart_affid"], True
    if sid == "ebay" and AFFILIATE["ebay_campid"]:
        return url + "&campid=" + AFFILIATE["ebay_campid"] + "&customid=funprintbridge&toolid=10001&mkevt=1", True
    if sid == "aliexpress" and AFFILIATE["aliexpress_link"]:
        return AFFILIATE["aliexpress_link"], True
    return url, False


def build_page(lang):
    import json

    t = TEXT[lang]
    page_url = SITE + ("bg/shop/" if lang == "bg" else "shop/")
    alt_url = SITE + ("shop/" if lang == "bg" else "bg/shop/")
    prefix = "../" if lang == "en" else "../../"   # up to docs/
    css = prefix + "assets/site.css"
    icon = prefix + "assets/favicon.svg"
    img_prefix = prefix + "assets/img/"

    nav = "\n".join(
        f'      <a href="{href}" rel="noopener">{label}</a>' if href.startswith("http")
        else f'      <a href="{href}">{label}</a>'
        for label, href in t["nav"]
    )
    nav += f'\n      <a href="{t["alt"]}" hreflang="{"bg" if lang == "en" else "en"}">{t["alt_lang"]}</a>'

    cards, items = [], []
    for i, store in enumerate(STORES, 1):
        url, aff = store_url(store)
        rel = "sponsored noopener nofollow" if aff else "noopener nofollow"
        btn = " primary" if i == 1 else ""
        cards.append(
            f'      <div class="card">\n'
            f'        <h3>{store["name"]}</h3>\n'
            f'        <p>{store[lang]}</p>\n'
            f'        <p><a class="btn{btn}" href="{url}" rel="{rel}">{store["btn_" + lang]}</a></p>\n'
            f'      </div>'
        )
        items.append({
            "@type": "ListItem",
            "position": i,
            "name": store["name"] + " - FunPrint MX06 / FunPrint Mini 58 mm BLE thermal printer",
            "url": url,
        })

    checks = "\n".join(f"      <li>{c}</li>" for c in t["check_items"])
    figures = []
    for (fname, w, h), cap in zip(IMAGES, t["photos_captions"]):
        figures.append(
            f'      <figure>\n'
            f'        <img src="{img_prefix}{fname}" width="{w}" height="{h}" loading="lazy" alt="{cap}">\n'
            f'        <figcaption>{cap}</figcaption>\n'
            f'      </figure>'
        )

    ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": t["title"],
        "description": t["desc"],
        "url": page_url,
        "inLanguage": lang,
        "isPartOf": {"@type": "WebSite", "name": "FunPrintBridge", "url": SITE},
        "mainEntity": {"@type": "ItemList", "numberOfItems": len(items), "itemListElement": items},
    }
    home_url = SITE if lang == "en" else SITE + "bg/"
    ld2 = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "FunPrintBridge", "item": home_url},
            {"@type": "ListItem", "position": 2, "name": t["stores_h"], "item": page_url},
        ],
    }
    other_lang = "bg" if lang == "en" else "en"
    OG_LOCALE = "en_US" if lang == "en" else "bg_BG"
    parts = []
    parts.append(f"""<!DOCTYPE html>
<html lang="{t["lang"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t["title"]}</title>
<meta name="description" content="{t["desc"]}">
<meta name="keywords" content="FunPrint MX06, FunPrint Mini, MX06 buy, 58mm thermal printer, cat printer, BLE thermal printer, where to buy MX06">
<meta name="author" content="vladi500k">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{page_url}">
<link rel="alternate" hreflang="en" href="{SITE}shop/">
<link rel="alternate" hreflang="bg" href="{SITE}bg/shop/">
<link rel="alternate" hreflang="x-default" href="{SITE}shop/">
<link rel="icon" href="{icon}" type="image/svg+xml">
<link rel="stylesheet" href="{css}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="FunPrintBridge">
<meta property="og:title" content="{t["title"]}">
<meta property="og:description" content="{t["desc"]}">
<meta property="og:url" content="{page_url}">
<meta property="og:image" content="{SITE}assets/img/og-image.png">
<meta property="og:locale" content="{OG_LOCALE}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
</script>
<script type="application/ld+json">
{json.dumps(ld2, ensure_ascii=False, indent=2)}
</script>
</head>
<body>
<header class="top">
  <div class="wrap">
    <a class="brand" href="../">FunPrint<span>Bridge</span></a>
    <nav>
{nav}
    </nav>
  </div>
</header>
""")
    hero_url, hero_aff = store_url(STORES[0])
    hero_rel = ("sponsored " if hero_aff else "") + "noopener nofollow"
    parts.append(f"""
<main class="wrap">
  <section class="hero" style="border-top:0">
    <h1>{t["h1"]}</h1>
    <p class="lead">{t["lead"]}</p>
    <div class="cta">
      <a class="btn primary" href="{hero_url}" rel="{hero_rel}">{STORES[0]["btn_" + lang]}</a>
      <a class="btn" href="#stores">{t["stores_h"]}</a>
      <a class="btn" href="{t["alt"]}" hreflang="{other_lang}">{t["alt_lang"]}</a>
    </div>
  </section>

  <section id="stores">
    <h2>{t["stores_h"]} <small>{t["stores_sub"]}</small></h2>
    <div class="grid">
{chr(10).join(cards)}
    </div>
  </section>

  <section id="photos">
    <div class="shots">
{chr(10).join(figures)}
    </div>
  </section>

  <section id="check">
    <h2>{t["check_h"]}</h2>
    <ul class="checks">
{checks}
    </ul>
    <h3>{t["other"]}</h3>
    <p class="sub">{t["other_text"]}</p>
  </section>

  <section id="disclosure">
    <h2>{t["disc_h"]}</h2>
    <p class="sub">{t["disc"]}</p>
  </section>
</main>

<footer>
  <div class="wrap">
    <p><strong>FunPrintBridge</strong> - {t["foot"]} · <a href="../">{t["back"]}</a> ·
      <a href="https://github.com/vladi500k/FunPrint">GitHub</a></p>
    <p><a href="{page_url}" hreflang="{t["lang"]}">{"English" if lang == "en" else "Български"}</a> ·
      <a href="{alt_url}" hreflang="{other_lang}">{t["alt_lang"]}</a></p>
  </div>
</footer>
</body>
</html>
""")
    return "".join(parts)


def main():
    for lang, sub in (("en", ("shop",)), ("bg", ("bg", "shop"))):
        out_dir = os.path.join(DOCS, *sub)
        os.makedirs(out_dir, exist_ok=True)
        out = os.path.join(out_dir, "index.html")
        html = build_page(lang)
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write(html)
        print("saved:", out, f"({len(html)} bytes)")
    print("\naffiliate status (GitHub repo Variables AMAZON_TAG, AMAZON_DE_TAG, FLIPKART_AFFID, "
          "EBAY_CAMPID, ALIEXPRESS_LINK, or the same env vars locally):")
    for store in STORES:
        url, aff = store_url(store)
        print(f"  {'AFFILIATE' if aff else 'plain    '}  {store['id']:<11} {url}")
    if not any(store_url(s)[1] for s in STORES):
        print("\n  -> no partner id configured yet: all links are plain product/search URLs")
        print("     see AFFILIATE_CHECKLIST.md for how to get the ids")
    # gentle format checks (see AFFILIATE_CHECKLIST.md)
    if AFFILIATE["amazon_tag"] and not AFFILIATE["amazon_tag"].endswith(("-20", "-21", "-22")):
        print("  WARNING: amazon_tag usually ends with -20 (US) or -21 (EU), e.g. name-20")
    if AFFILIATE["amazon_de_tag"] and not AFFILIATE["amazon_de_tag"].endswith("-21"):
        print("  WARNING: amazon_de_tag usually ends with -21, e.g. name-21")
    if AFFILIATE["ebay_campid"] and not AFFILIATE["ebay_campid"].isdigit():
        print("  WARNING: ebay_campid is a numeric campaign id (e.g. 5338123456)")
    if AFFILIATE["aliexpress_link"] and not AFFILIATE["aliexpress_link"].startswith("http"):
        print("  WARNING: aliexpress_link must be a full https://s.click.aliexpress.com/... link")
    if AFFILIATE["flipkart_affid"] and " " in AFFILIATE["flipkart_affid"]:
        print("  WARNING: flipkart_affid must not contain spaces")


if __name__ == "__main__":
    main()



