# -*- coding: utf-8 -*-
"""Tekbir Hurdacılık — statik site üretici.
Çalıştır:  python -I -X utf8 _kaynak/build.py   (çıktı: klasör kökü)
Görseller: _kaynak/foto/<ad>.jpg|png  (hero, logo.png, simge.png ve tür/hizmet foto adları)"""
import html, json, shutil, sys, datetime
from pathlib import Path
from urllib.parse import quote

KAY = Path(__file__).resolve().parent
KOK = KAY.parent
sys.path.insert(0, str(KAY))
from veri import FIRMA, TURLER, HIZMETLER, ILCELER, GRUP_METIN, REHBER, SSS  # noqa: E402
from PIL import Image, ImageOps  # noqa: E402

h = html.escape
ALAN = FIRMA["alan"].rstrip("/")
TEL, TELG = FIRMA["tel"], FIRMA["tel_goster"]
WA = f"https://wa.me/{FIRMA['wa']}?text={quote('Merhaba, hurda satmak istiyorum. Adres ve fotoğraf gönderiyorum.')}"
ADRES_TAM = f"{FIRMA['sokak']}, {FIRMA['ilce']} / {FIRMA['il']}"
HARITA = "https://www.google.com/maps/search/?api=1&query=" + quote(f"{FIRMA['sokak']} {FIRMA['ilce']} {FIRMA['il']}")
SURUM = datetime.date.today().strftime("%y%m%d")
BUGUN = datetime.date.today().isoformat()
KORU = {"_kaynak", ".git", ".gitignore", "README.md", "CNAME", ".nojekyll"}
GENISLIK = (480, 800, 1200)
FOTO = {}          # ad -> (w, h)
LOGO = None
SAYFALAR = []      # sitemap için (yol, öncelik)

# ------------------------------------------------------------------ görseller
def gorselleri_hazirla():
    global LOGO
    hedef = KOK / "img"
    if hedef.exists():
        shutil.rmtree(hedef)
    hedef.mkdir()
    kl = KAY / "foto"
    for dosya in sorted(kl.glob("*")):
        if dosya.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp") or dosya.stem in ("logo", "simge"):
            continue
        ad = dosya.stem
        im = ImageOps.exif_transpose(Image.open(dosya)).convert("RGB")
        FOTO[ad] = im.size
        for g in GENISLIK:
            k = im if im.width <= g else im.resize((g, round(im.height * g / im.width)), Image.LANCZOS)
            k.save(hedef / f"{ad}-{g}.webp", "WEBP", quality=76, method=6)
        if ad == "hero":
            ImageOps.fit(im, (1200, 630), Image.LANCZOS).save(hedef / "paylasim.jpg", "JPEG", quality=82)
    lg = kl / "logo.png"
    if lg.exists():
        im = Image.open(lg).convert("RGBA")
        k = im.resize((360, round(im.height * 360 / im.width)), Image.LANCZOS)
        k.save(hedef / "logo.webp", "WEBP", quality=92)
        LOGO = k.size
    sm = kl / "simge.png"
    if sm.exists():
        im = Image.open(sm).convert("RGBA")
        im.resize((180, 180), Image.LANCZOS).save(KOK / "apple-touch-icon.png", optimize=True)
        im.resize((48, 48), Image.LANCZOS).save(KOK / "favicon.png", optimize=True)


def foto(ad, alt, sizes="(max-width: 760px) 100vw, 33vw", once=False, sinif=""):
    if ad not in FOTO:
        return ""
    w, hh = FOTO[ad]
    kaynak, gor = [], set()
    for g in GENISLIK:
        gg = min(g, w)
        if gg not in gor:
            gor.add(gg)
            kaynak.append(f"/img/{ad}-{g}.webp {gg}w")
    yuk = 'fetchpriority="high"' if once else 'loading="lazy"'
    sn = f' class="{sinif}"' if sinif else ""
    return (f'<img{sn} src="/img/{ad}-800.webp" srcset="{", ".join(kaynak)}" sizes="{sizes}" '
            f'width="{w}" height="{hh}" alt="{h(alt)}" {yuk} decoding="async">')


# ------------------------------------------------------------------ ikonlar
def svg(yol, vb="0 0 24 24"):
    return f'<svg viewBox="{vb}" aria-hidden="true" focusable="false">{yol}</svg>'

S_TEL = svg('<path d="M6.6 10.8a15 15 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25c1.1.37 2.3.57 3.6.57a1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/>')
S_WA = svg('<path d="M12 2.2a9.8 9.8 0 0 0-8.4 14.9L2.2 21.8l4.8-1.3A9.8 9.8 0 1 0 12 2.2zm0 17.9c-1.5 0-2.9-.4-4.2-1.1l-.3-.2-2.9.8.8-2.8-.2-.3A8.1 8.1 0 1 1 12 20.1zm4.4-6c-.2-.1-1.4-.7-1.7-.8-.2-.1-.4-.1-.5.1l-.8 1c-.1.2-.3.2-.5.1a6.6 6.6 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.5-.4h-.5a.9.9 0 0 0-.7.3 2.8 2.8 0 0 0-.9 2.1c0 1.3.9 2.5 1 2.6.1.2 1.8 2.8 4.5 3.9 1.7.7 2.3.7 3.1.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3z"/>')
S_KONUM = svg('<path d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/>')
S_OK = svg('<path d="M9.5 16.2 5.3 12l-1.4 1.4 5.6 5.6L20.1 8.4 18.7 7z"/>')
S_SAG = svg('<path d="M9 5.6 7.6 7l5 5-5 5L9 18.4l6.4-6.4z"/>')
S_MENU = svg('<path d="M3 6h18v2H3zm0 5h18v2H3zm0 5h18v2H3z"/>')
IKON = {
    "kamyon": '<path d="M2 6h11v9H2zm11 3h4l3 3.2V15h-7z"/><circle cx="6" cy="17" r="2"/><circle cx="17" cy="17" r="2"/>',
    "terazi": '<path d="M11 3h2v3h6l2.5 6a3.5 3.5 0 0 1-7 0L17 6.9h-4V19h4v2H7v-2h4V6.9H7L9.5 12a3.5 3.5 0 0 1-7 0L5 6h6z"/>',
    "harita": '<path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2zm0 2.1 6 2v11.8l-6-2z"/>',
    "kol": '<path d="M7 11V5a2 2 0 1 1 4 0v4.5l5.6 1.1A2.5 2.5 0 0 1 18.6 13l-.9 5.6A3 3 0 0 1 14.8 21H10a3 3 0 0 1-2.4-1.2L4 15l1.4-1.6z"/>',
    "foto": '<path d="M8.5 5 7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-1.5-2zM12 17a4 4 0 1 1 0-8 4 4 0 0 1 0 8z"/>',
    "saat": '<path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm1 10.4 3.5 2.1-1 1.7L11 13V7h2z"/>',
    "demir": '<rect x="3" y="5" width="18" height="3.5" rx=".8"/><rect x="3" y="10.3" width="18" height="3.5" rx=".8" opacity=".75"/><rect x="3" y="15.6" width="18" height="3.5" rx=".8" opacity=".5"/>',
    "bakir": '<path d="M4 18c6 0 5-11 11-11h5" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"/><circle cx="19.5" cy="7" r="2.2"/>',
    "aluminyum": '<path d="M4 4h16v16H4zm2 2v5h5V6zm7 0v5h5V6zm-7 7v5h5v-5zm7 0v5h5v-5z"/>',
    "sari": '<path d="M5 9h8V6h3v3h3v4h-3v7h-3v-7H5z"/>',
    "krom": '<path d="M12 2 4 6v6c0 5 3.4 8.6 8 10 4.6-1.4 8-5 8-10V6zm0 3.2 5 2.5v4.3c0 3.3-2 5.9-5 7.1z"/>',
    "kablo": '<path d="M7 2h2v4h2V2h2v4h1v4a5 5 0 0 1-4 4.9V18a2 2 0 0 0 4 0v-1a4 4 0 0 1 8 0v5h-2v-5a2 2 0 0 0-4 0v1a4 4 0 0 1-8 0v-3.1A5 5 0 0 1 4 10V6h3z"/>',
    "aku": '<path d="M6 4h3v2h6V4h3v2h3v14H3V6h3zm1 7v2h4v-2zm8-1v1h-1.5v2H15v1.5h2V13h1.5v-2H17v-1z"/>',
    "beyaz": '<path d="M6 2h12a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2zm0 7v11h12V9zm2-5v3h2V4zm0 8h2v4H8z"/>',
    "klima": '<path d="M3 5h18v8H3zm2 5v1h14v-1zm1 5 1.4 1.4-2 2L4 17zm6 0h-1v4h2v-4zm6 0-1.4 1.4 2 2 1.4-1.4z"/>',
    "karisik": '<path d="M4 14h7v7H4zm9-1 4-8 4 8zm-6-3a4 4 0 1 1 0-8 4 4 0 0 1 0 8zm10 4h3v7h-7v-3h4z"/>',
    "ev": '<path d="M12 3 2 11h3v10h5v-6h4v6h5V11h3z"/>',
    "fabrika": '<path d="M2 21V10l6 3V9l6 3V4h3v8l5-1v10z"/>',
    "santiye": '<path d="M3 21v-2h2V9l7-6 7 6v10h2v2zm6-2h6v-6H9z"/><path d="M2 5h9v2H2z"/>',
    "sera": '<path d="M2 21V11a10 10 0 0 1 20 0v10zm2-2h3v-7H4zm5 0h6v-9a6 6 0 0 0-6 0zm8 0h3v-7h-3z"/>',
}

def ikon(ad):
    return svg(IKON[ad])

LOGO_SVG = ('<svg class="tk-mark" viewBox="0 0 48 48" aria-hidden="true"><rect width="48" height="48" rx="12" fill="#ff7a1a"/>'
            '<path d="M12 13h24v6h-9v17h-6V19h-9z" fill="#0b2236"/>'
            '<path d="M34 28a10 10 0 0 1-6 9l1.6 2.6-6.3-.6 2.7-5.6 1.2 2a7 7 0 0 0 3.8-6.4z" fill="#fff"/></svg>')

# ------------------------------------------------------------------ yardımcılar
def url(slug):
    return f"/{slug}/" if slug else "/"

def ara(etiket=None, sinif="tk-btn tk-btn--ara", yer=""):
    e = etiket or f"Ara: {TELG}"
    return f'<a class="{sinif}" href="tel:{TEL}" data-olay="arama_tiklama" data-yer="{yer}">{S_TEL}<span>{h(e)}</span></a>'

def wa(etiket="WhatsApp'tan yaz", sinif="tk-btn tk-btn--wa", yer=""):
    return f'<a class="{sinif}" href="{WA}" target="_blank" rel="noopener" data-olay="whatsapp_tiklama" data-yer="{yer}">{S_WA}<span>{h(etiket)}</span></a>'

def kirinti(zincir):
    """zincir: [(ad, slug|None), ...] ana sayfa hariç"""
    li = ['<li><a href="/">Ana sayfa</a></li>']
    jl = [{"@type": "ListItem", "position": 1, "name": "Ana sayfa", "item": ALAN + "/"}]
    for i, (ad, slug) in enumerate(zincir, 2):
        if slug is not None:
            li.append(f'<li><a href="{url(slug)}">{h(ad)}</a></li>')
        else:
            li.append(f'<li aria-current="page">{h(ad)}</li>')
        jl.append({"@type": "ListItem", "position": i, "name": ad, **({"item": ALAN + url(slug)} if slug is not None else {})})
    return (f'<nav class="tk-krm" aria-label="Sayfa yolu"><ol>{"".join(li)}</ol></nav>',
            {"@type": "BreadcrumbList", "itemListElement": jl})

def isletme_ld():
    d = {
        "@type": ["LocalBusiness", "RecyclingCenter"], "@id": ALAN + "/#isletme",
        "name": FIRMA["ad"], "url": ALAN + "/", "telephone": TEL,
        "address": {"@type": "PostalAddress", "streetAddress": FIRMA["sokak"], "addressLocality": FIRMA["ilce"],
                    "addressRegion": FIRMA["il"], "postalCode": FIRMA["posta"], "addressCountry": "TR"},
        "areaServed": [{"@type": "City", "name": f"{i['ad']}, Mersin"} for i in ILCELER],
        "hasMap": HARITA,
        "makesOffer": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": t["ad"] + " alımı"}} for t in TURLER],
    }
    if "hero" in FOTO:
        d["image"] = ALAN + "/img/paylasim.jpg"
    return d

def sss_ld(liste):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": s, "acceptedAnswer": {"@type": "Answer", "text": c}} for s, c in liste]}

def sss_html(liste, baslik="Sık sorulan sorular", alt=None):
    ic = "".join(f'<details class="tk-sss__k"><summary>{h(s)}</summary><p>{h(c)}</p></details>' for s, c in liste)
    a = f'<p class="tk-bas__alt">{h(alt)}</p>' if alt else ""
    return f'<section class="tk-blok" id="sorular"><div class="tk-kap tk-kap--dar"><div class="tk-bas"><h2>{h(baslik)}</h2>{a}</div><div class="tk-sss">{ic}</div></div></section>'

# ------------------------------------------------------------------ iskelet
NAV = [("Hurda Türleri", "hurda-turleri"), ("Hizmetler", "hizmetler"), ("İlçeler", "mersin-ilceleri"),
       ("Rehber", "rehber"), ("SSS", "sss"), ("İletişim", "iletisim")]

def ust(aktif):
    marka = (f'<img src="/img/logo.webp" width="{LOGO[0]}" height="{LOGO[1]}" alt="{h(FIRMA["ad"])}" class="tk-logo-img">' if LOGO else
             f'{LOGO_SVG}<span class="tk-marka__y"><b>{h(FIRMA["ad"])}</b><small>Mersin · Hurda Alımı</small></span>')
    li = "".join(f'<li><a href="{url(s)}"{" aria-current=page" if s == aktif else ""}>{h(a)}</a></li>' for a, s in NAV)
    return f'''<div class="tk-serit"><div class="tk-kap"><span>{S_KONUM}{h(FIRMA["ilce"])} / {h(FIRMA["il"])} · Mersin'in 13 ilçesine adresten alım</span><a href="tel:{TEL}" data-olay="arama_tiklama" data-yer="serit">{h(TELG)}</a></div></div>
<header class="tk-ust"><div class="tk-kap tk-ust__ic">
<a class="tk-marka" href="/" aria-label="{h(FIRMA["ad"])} ana sayfa">{marka}</a>
<nav class="tk-nav" id="tk-nav" aria-label="Ana menü"><ul>{li}</ul></nav>
{ara(TELG, "tk-btn tk-btn--ara tk-ust__ara", "ust")}
<button class="tk-menu" type="button" aria-controls="tk-nav" aria-expanded="false" aria-label="Menüyü aç">{S_MENU}</button>
</div></header>'''

def alt():
    SIMGE_HTML = '<img class="tk-mark" src="/apple-touch-icon.png" width="44" height="44" alt="">' if (KAY / "foto" / "simge.png").exists() else LOGO_SVG
    t = "".join(f'<li><a href="{url(x["slug"])}">{h(x["ad"])}</a></li>' for x in TURLER[:8])
    i = "".join(f'<li><a href="{url(x["slug"])}">{h(x["ad"])} hurdacı</a></li>' for x in ILCELER)
    s = "".join(f'<li><a href="{url(x["slug"])}">{h(x["ad"])}</a></li>' for x in HIZMETLER)
    yil = datetime.date.today().year
    return f'''<section class="tk-cagri"><div class="tk-kap tk-cagri__ic">
<div><h2>Hurdanız mı var? Adresinize gelelim.</h2><p>Ne olduğunu kısaca anlatın ya da fotoğraf gönderin; Mersin'in neresinde olursanız olun gün ve saati birlikte belirleyelim.</p></div>
<div class="tk-cagri__b">{ara(yer="cagri")}{wa(yer="cagri")}</div></div></section>
<footer class="tk-alt"><div class="tk-kap tk-alt__ic">
<div class="tk-alt__k"><a class="tk-marka tk-marka--acik" href="/">{SIMGE_HTML}<span class="tk-marka__y"><b>{h(FIRMA["ad"])}</b><small>Mersin · Hurda Alımı</small></span></a>
<p>Mersin'in tüm ilçelerinde evden, iş yerinden, şantiyeden ve seradan metal hurda alımı.</p>
<address>{S_KONUM}<span>{h(ADRES_TAM)}</span></address>
<p><a href="tel:{TEL}" data-olay="arama_tiklama" data-yer="alt">{S_TEL}{h(TELG)}</a></p></div>
<div class="tk-alt__k"><h3>Hurda türleri</h3><ul>{t}<li><a href="/hurda-turleri/">Tümü →</a></li></ul></div>
<div class="tk-alt__k"><h3>Hizmet bölgeleri</h3><ul class="tk-alt__iki">{i}</ul></div>
<div class="tk-alt__k"><h3>Hizmetler</h3><ul>{s}</ul><h3>Kurumsal</h3><ul><li><a href="/hakkimizda/">Hakkımızda</a></li><li><a href="/rehber/">Hurda rehberi</a></li><li><a href="/iletisim/">İletişim</a></li><li><a href="/gizlilik/">Gizlilik ve çerezler</a></li></ul></div>
</div><div class="tk-kap tk-alt__son"><span>© {yil} {h(FIRMA["ad"])}</span><span>Görseller temsilidir.</span></div></footer>
<div class="tk-mob" role="group" aria-label="Hızlı iletişim">{ara("Hemen Ara", "tk-mob__a", "mobil")}{wa("WhatsApp", "tk-mob__w", "mobil")}</div>'''

def sayfa(yol, baslik, aciklama, govde, ld=None, aktif="", oncelik="0.6", gorsel=None, robots="index, follow"):
    tam = ALAN + url(yol)
    ldl = [isletme_ld()] + (ld or [])
    ld_json = json.dumps({"@context": "https://schema.org", "@graph": ldl}, ensure_ascii=False, separators=(",", ":"))
    pay = ALAN + "/img/paylasim.jpg" if "hero" in FOTO else ""
    gtm_bas = gtm_govde = ""
    if FIRMA["gtm"]:
        g = FIRMA["gtm"]
        gtm_bas = f"<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{g}');</script>"
        gtm_govde = f'<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={g}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>'
    if FIRMA.get("aw"):
        don = json.dumps({"arama_tiklama": FIRMA["aw_tel"], "whatsapp_tiklama": FIRMA["aw_wa"]})
        gtm_bas += (f'<script async src="https://www.googletagmanager.com/gtag/js?id={FIRMA["aw"]}"></script>'
                    f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{FIRMA['aw']}');"+(f"gtag('config','{FIRMA['ga4']}');" if FIRMA.get('ga4') else '')+f"window.TK_DON={don};</script>")
    gsc = f'<meta name="google-site-verification" content="{FIRMA["gsc"]}">' if FIRMA["gsc"] else ""
    on = ""
    if gorsel and gorsel in FOTO:
        on = f'<link rel="preload" as="image" href="/img/{gorsel}-800.webp" imagesrcset="/img/{gorsel}-480.webp 480w, /img/{gorsel}-800.webp 800w, /img/{gorsel}-1200.webp 1200w" imagesizes="(max-width: 900px) 100vw, 55vw" fetchpriority="high">'
    ikon_l = '<link rel="icon" href="/favicon.png" type="image/png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">' if (KAY / "foto" / "simge.png").exists() else '<link rel="icon" href="/favicon.svg" type="image/svg+xml">'
    doc = f'''<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{h(baslik)}</title>
<meta name="description" content="{h(aciklama)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{tam}">
<meta name="theme-color" content="#0b2236">
<meta name="geo.region" content="TR-33"><meta name="geo.placename" content="{h(FIRMA['ilce'])}, Mersin">
<meta property="og:type" content="website"><meta property="og:locale" content="tr_TR"><meta property="og:site_name" content="{h(FIRMA['ad'])}">
<meta property="og:title" content="{h(baslik)}"><meta property="og:description" content="{h(aciklama)}"><meta property="og:url" content="{tam}">
{f'<meta property="og:image" content="{pay}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">' if pay else ''}
{gsc}{ikon_l}
<link rel="preload" href="/font/montserrat.woff2" as="font" type="font/woff2" crossorigin>
{on}
<link rel="stylesheet" href="/tk.css?v={SURUM}">
<script type="application/ld+json">{ld_json}</script>
{gtm_bas}
</head>
<body>
{gtm_govde}<a class="tk-atla" href="#icerik">İçeriğe geç</a>
{ust(aktif)}
<main id="icerik">
{govde}
</main>
{alt()}
<script src="/tk.js?v={SURUM}" defer></script>
</body>
</html>
'''
    hedef = KOK / (yol if yol else "") / "index.html" if yol != "404" else KOK / "404.html"
    hedef.parent.mkdir(parents=True, exist_ok=True)
    hedef.write_text(doc, encoding="utf-8")
    if robots.startswith("index") and yol != "404":
        SAYFALAR.append((url(yol), oncelik))


def sayfa_bas(ust_etiket, baslik, giris, foto_ad=None, foto_alt="", butonlar=True, krm=""):
    gor = foto(foto_ad, foto_alt, "(max-width: 900px) 100vw, 45vw", once=True, sinif="tk-sb__img") if foto_ad else ""
    b = f'<div class="tk-sb__b">{ara(yer="sayfa_bas")}{wa(yer="sayfa_bas")}</div>' if butonlar else ""
    return f'''<section class="tk-sb{" tk-sb--gorsel" if gor else ""}"><div class="tk-kap">{krm}<div class="tk-sb__ic">
<div class="tk-sb__y"><span class="tk-rozet">{h(ust_etiket)}</span><h1>{baslik}</h1><p class="tk-sb__p">{h(giris)}</p>{b}</div>
{f'<figure class="tk-sb__f">{gor}</figure>' if gor else ''}
</div></div></section>'''


# ------------------------------------------------------------------ bileşenler
ADIMLAR = [
    ("kol", "Arayın ya da yazın", "Hurdanın ne olduğunu, yaklaşık miktarını ve adresinizi söyleyin."),
    ("foto", "Fotoğraf gönderin", "WhatsApp'tan birkaç fotoğraf, aracı ve ekibi doğru planlamamızı sağlar."),
    ("kamyon", "Adrese gelelim", "Belirlediğimiz gün ve saatte gelir, yüklemeyi biz yaparız."),
    ("terazi", "Tartı ve değerlendirme", "Hurda türlerine göre ayrılır, tartılır ve değerlendirme sizinle paylaşılır."),
]

def adimlar(baslik="Hurda satışı 4 adımda", alt_m="Telefonla başlayan ve adresinizde biten sade bir süreç."):
    k = "".join(f'<li class="tk-adim"><span class="tk-adim__n">{n}</span><span class="tk-adim__i">{ikon(i)}</span><h3>{h(a)}</h3><p>{h(m)}</p></li>'
                for n, (i, a, m) in enumerate(ADIMLAR, 1))
    return f'<section class="tk-blok tk-blok--acik" id="surec"><div class="tk-kap"><div class="tk-bas"><h2>{h(baslik)}</h2><p class="tk-bas__alt">{h(alt_m)}</p></div><ol class="tk-adimlar">{k}</ol></div></section>'

def tur_kartlari(liste=TURLER, baslik="Aldığımız hurda türleri", alt_m="Her türün nasıl ayrılacağını ve neleri kapsadığını ilgili sayfada anlattık.", ilce=None):
    k = []
    for t in liste:
        g = foto(t["foto"], f"{t['ad']} hurdası (temsili görsel)", "(max-width: 600px) 100vw, (max-width: 1000px) 50vw, 25vw")
        ust_ = f'<div class="tk-kart__g">{g}</div>' if g else f'<div class="tk-kart__g tk-kart__g--ikon">{ikon(t["ikon"])}</div>'
        ad = f"{ilce} {t['kisa'].lower()} hurda" if ilce else t["ad"]
        k.append(f'<li class="tk-kart">{ust_}<div class="tk-kart__y"><h3><a href="{url(t["slug"])}">{h(t["ad"])}</a></h3><p>{h(t["ozet"])}</p><span class="tk-kart__l">Ayrıntılar {S_SAG}</span></div></li>')
    return f'<section class="tk-blok" id="turler"><div class="tk-kap"><div class="tk-bas"><h2>{h(baslik)}</h2><p class="tk-bas__alt">{h(alt_m)}</p></div><ul class="tk-kartlar">{"".join(k)}</ul></div></section>'

def hizmet_kartlari(baslik="Nereden hurda alıyoruz?"):
    k = []
    for s in HIZMETLER:
        g = foto(s["foto"], f"{s['ad']} (temsili görsel)", "(max-width: 600px) 100vw, 50vw")
        ust_ = f'<div class="tk-hk__g">{g}</div>' if g else f'<div class="tk-hk__g tk-hk__g--ikon">{ikon(s["ikon"])}</div>'
        k.append(f'<li class="tk-hk">{ust_}<div class="tk-hk__y"><span class="tk-hk__i">{ikon(s["ikon"])}</span><h3><a href="{url(s["slug"])}">{h(s["ad"])}</a></h3><p>{h(s["ozet"])}</p></div></li>')
    return f'<section class="tk-blok tk-blok--acik" id="hizmetler"><div class="tk-kap"><div class="tk-bas"><h2>{h(baslik)}</h2></div><ul class="tk-hkler">{"".join(k)}</ul></div></section>'

def ilce_izgara(baslik="Mersin'in 13 ilçesinde hurda alımı", haric=None):
    k = []
    for i in ILCELER:
        if i["slug"] == haric:
            continue
        g, _ = GRUP_METIN[i["grup"]]
        k.append(f'<li><a class="tk-ilce tk-ilce--{i["grup"]}" href="{url(i["slug"])}"><b>{h(i["ad"])}</b><small>{h(g)}</small></a></li>')
    ack = "".join(f'<li><i class="tk-nokta tk-nokta--{a}"></i><b>{h(b)}:</b> {h(c)}</li>' for a, (b, c) in GRUP_METIN.items())
    return f'''<section class="tk-blok" id="ilceler"><div class="tk-kap"><div class="tk-bas"><h2>{h(baslik)}</h2>
<p class="tk-bas__alt">İşletmemiz Toroslar'da. Mersin'in her ilçesine geliyoruz; mesafeye göre geliş günümüz değişiyor.</p></div>
<ul class="tk-ilceler">{"".join(k)}</ul><ul class="tk-lejant">{ack}</ul></div></section>'''

def rehber_kartlari(liste=REHBER, baslik="Hurda rehberi"):
    k = "".join(f'<li class="tk-rk"><span class="tk-rk__e">Rehber</span><h3><a href="{url("rehber/" + r["slug"])}">{h(r["baslik"])}</a></h3><p>{h(r["ozet"])}</p><span class="tk-kart__l">Okuyun {S_SAG}</span></li>' for r in liste)
    return f'<section class="tk-blok tk-blok--acik" id="rehber"><div class="tk-kap"><div class="tk-bas"><h2>{h(baslik)}</h2><p class="tk-bas__alt">Hurdanızı satmadan önce işinize yarayacak kısa ve pratik bilgiler.</p></div><ul class="tk-rkler">{k}</ul></div></section>'

GUVEN = [("kamyon", "Adresten alım", "Evden, iş yerinden, şantiyeden"),
         ("terazi", "Tartı sizinle", "Türlerine göre ayrılarak"),
         ("harita", "13 ilçe", "Mersin'in tamamı"),
         ("foto", "Fotoğrafla ön bilgi", "WhatsApp'tan gönderin")]

def guven_seridi():
    k = "".join(f'<li><span>{ikon(i)}</span><div><b>{h(a)}</b><small>{h(m)}</small></div></li>' for i, a, m in GUVEN)
    return f'<div class="tk-guven"><div class="tk-kap"><ul>{k}</ul></div></div>'


# ------------------------------------------------------------------ sayfalar
def ana_sayfa():
    hero_img = foto("hero", "Hurdacı, apartman önünde çamaşır makinesi, bakır boru ve profil hurdasını kamyonete yüklüyor (temsili görsel)", "(max-width: 900px) 100vw, 58vw", once=True, sinif="tk-hero__img")
    govde = f'''<section class="tk-hero"><div class="tk-hero__f">{hero_img}</div><div class="tk-kap tk-hero__ic">
<div class="tk-hero__y">
<span class="tk-rozet tk-rozet--parla">Toroslar merkezli · Mersin geneli</span>
<h1>Mersin hurda alımı: <em>adresinizden alıyoruz</em></h1>
<p class="tk-hero__p">Demir, bakır, alüminyum, kablo, akü, beyaz eşya ve klima hurdalarınızı evden, iş yerinden, şantiyeden ve seradan alıyoruz. Tarsus'tan Anamur'a Mersin'in 13 ilçesine geliyoruz.</p>
<a class="tk-hero__tel" href="tel:{TEL}" data-olay="arama_tiklama" data-yer="hero_numara"><small>Hurda hattı</small><b>{h(TELG)}</b></a>
<div class="tk-hero__b">{ara("Hemen Ara", yer="hero")}{wa(yer="hero")}</div>
</div></div></section>
{guven_seridi()}
{tur_kartlari()}
{adimlar()}
<section class="tk-blok"><div class="tk-kap tk-iki">
<div class="tk-iki__y"><span class="tk-rozet">Tekbir Hurdacılık</span><h2>Hurdayı ayırarak, tartarak, açıkça konuşarak alıyoruz</h2>
<p>Toroslar Yalınayak Mahallesi'ndeki adresimizden Mersin'in dört bir yanına hurda alımına gidiyoruz. Hurdanın türünü ve miktarını önceden konuşuyor, gelmeden önce mümkünse fotoğrafla görüyoruz. Böylece doğru araçla, doğru sayıda kişiyle geliyoruz.</p>
<ul class="tk-tik">
<li>{S_OK}<span><b>Türlerine göre ayırma:</b> Demir, bakır, alüminyum, sarı ve paslanmaz ayrı değerlendirilir.</span></li>
<li>{S_OK}<span><b>Yükleme bizden:</b> Kattan indirme, taşıma ve araca yükleme ekibimizin işi.</span></li>
<li>{S_OK}<span><b>Sabit liste yerine güncel bilgi:</b> Metal fiyatları sık değiştiği için fiyatı yükü gördükten sonra konuşuyoruz.</span></li>
<li>{S_OK}<span><b>Az miktar da olur:</b> Birkaç parça eşya için de arayabilirsiniz.</span></li>
</ul>
<a class="tk-metin-l" href="/hakkimizda/">Hakkımızda daha fazlası {S_SAG}</a></div>
<figure class="tk-iki__f">{foto("karisik", "Türlerine göre ayrılmayı bekleyen karışık metal hurda (temsili görsel)", "(max-width: 900px) 100vw, 45vw")}<figcaption>Karışık yükleri yerinde türlerine göre ayırıyoruz.</figcaption></figure>
</div></section>
{hizmet_kartlari()}
{ilce_izgara()}
{rehber_kartlari(REHBER[:3])}
{sss_html(SSS[:6], alt="Daha fazlası için SSS sayfamıza bakabilirsiniz.")}'''
    sayfa("", "Mersin Hurda Alımı | Tekbir Hurdacılık – Adresten Hurda Alan Hurdacı",
          "Mersin'in 13 ilçesinde demir, bakır, alüminyum, kablo, akü, beyaz eşya ve klima hurdası alımı. Tekbir Hurdacılık adresinize gelir: 0536 695 33 51",
          govde, [sss_ld(SSS[:6]), {"@type": "WebSite", "@id": ALAN + "/#site", "url": ALAN + "/", "name": FIRMA["ad"], "inLanguage": "tr-TR"}],
          oncelik="1.0", gorsel="hero")


def tur_sayfasi(t):
    krm, krm_ld = kirinti([("Hurda Türleri", "hurda-turleri"), (t["ad"], None)])
    ornek = "".join(f"<li>{S_OK}<span>{h(o)}</span></li>" for o in t["ornek"])
    diger = [x for x in TURLER if x["slug"] != t["slug"]]
    ilce_l = "".join(f'<li><a href="{url(i["slug"])}">{h(i["ad"])}</a></li>' for i in ILCELER)
    sss = [(f"{t['ad']} fiyatı ne kadar?", f"{t['ad']} fiyatı; hurdanın temizliğine, sınıfına, miktarına ve günlük piyasa koşullarına göre değişir. Sabit liste yayınlamıyoruz. Fotoğraf gönderirseniz telefonda güncel ve yaklaşık bilgi veririz."),
           (f"{t['ad']} için adrese geliyor musunuz?", "Evet. Mersin'in 13 ilçesinde adresten alım yapıyoruz. Merkez ilçelere çoğu zaman aynı gün, uzak ilçelere planlı günlerde geliyoruz."),
           ("Hurdayı ayırmam gerekiyor mu?", "Zorunlu değil; karışık yükü yerinde ayırabiliriz. Ancak türlerine göre ayrılmış ve temiz hurda daha hızlı ve net değerlendirilir.")]
    govde = f'''{sayfa_bas("Hurda türü", h(t["ad"]) + " Alımı – Mersin", t["ozet"] + " Mersin'in tüm ilçelerinde adresten alıyoruz.", t["foto"], f"{t['ad']} hurdası (temsili görsel)", krm=krm)}
<section class="tk-blok"><div class="tk-kap tk-icerik">
<article class="tk-yazi">
<h2>Hangi {h(t["kisa"].lower())} hurdalarını alıyoruz?</h2>
<ul class="tk-tik tk-tik--iki">{ornek}</ul>
<h2>Satmadan önce nasıl ayırmalı?</h2>
<p>{h(t["ayir"])}</p>
<div class="tk-not"><b>İpucu:</b> Yükün birkaç fotoğrafını <a href="{WA}" target="_blank" rel="noopener" data-olay="whatsapp_tiklama" data-yer="tur_ipucu">WhatsApp'tan gönderin</a>; hangi sınıfa girdiğini ve nasıl değerlendirileceğini telefonda konuşalım.</div>
<h2>Mersin'de {h(t["kisa"].lower())} hurda alımı</h2>
<p>{h(t["mersin"])}</p>
<p>Fiyat konusunda net olmak istiyoruz: Metal fiyatları borsa ve kura bağlı olarak sık değişir, bu yüzden sitemizde sabit bir fiyat listesi bulunmaz. Güncel bilgi için <a href="tel:{TEL}" data-olay="arama_tiklama" data-yer="tur_metin">{h(TELG)}</a> numarasından bize ulaşabilirsiniz. Fiyatın neye göre değiştiğini <a href="/rehber/hurda-fiyatlari-neye-gore-belirlenir/">bu yazıda</a> anlattık.</p>
</article>
<aside class="tk-yan">
<div class="tk-yan__k tk-yan__k--koyu"><h3>{h(t["ad"])} satmak mı istiyorsunuz?</h3><p>Arayın ya da fotoğraf gönderin, adresinize gelelim.</p>{ara(yer="yan")}{wa(yer="yan")}</div>
<div class="tk-yan__k"><h3>Hizmet verdiğimiz ilçeler</h3><ul class="tk-cipler">{ilce_l}</ul></div>
</aside></div></section>
{adimlar("Nasıl çalışıyoruz?")}
{tur_kartlari(diger[:4], "Diğer hurda türleri", "Aynı yükte birden fazla tür varsa hepsini birlikte alıyoruz.")}
{sss_html(sss, f"{t['ad']} hakkında sorular")}'''
    sayfa(t["slug"], f"{t['ad']} Alımı Mersin | Adresten Alım – {FIRMA['ad']}",
          f"Mersin'de {t['ad'].lower()} alımı: {t['ozet']} 13 ilçede adresten alım. {TELG}",
          govde, [krm_ld, sss_ld(sss)], aktif="hurda-turleri", oncelik="0.8", gorsel=t["foto"])


def hizmet_sayfasi(s):
    krm, krm_ld = kirinti([("Hizmetler", "hizmetler"), (s["ad"], None)])
    madde = "".join(f'<li class="tk-madde"><span>{S_OK}</span><div><h3>{h(a)}</h3><p>{h(m)}</p></div></li>' for a, m in s["maddeler"])
    tur_l = "".join(f'<li><a href="{url(t["slug"])}">{h(t["ad"])}</a></li>' for t in TURLER)
    govde = f'''{sayfa_bas("Hizmet", h(s["ad"]) + " – Mersin", s["ozet"], s["foto"], f"{s['ad']} (temsili görsel)", krm=krm)}
<section class="tk-blok"><div class="tk-kap tk-icerik">
<article class="tk-yazi"><p class="tk-giris">{h(s["giris"])}</p>
<ul class="tk-maddeler">{madde}</ul>
<h2>Bu hizmette aldığımız hurdalar</h2><ul class="tk-cipler">{tur_l}</ul></article>
<aside class="tk-yan"><div class="tk-yan__k tk-yan__k--koyu"><h3>Hemen planlayalım</h3><p>Adresinizi ve yükü kısaca anlatın; gün ve saati birlikte belirleyelim.</p>{ara(yer="yan")}{wa(yer="yan")}</div>
<div class="tk-yan__k"><h3>Diğer hizmetler</h3><ul class="tk-liste">{"".join(f'<li><a href="{url(x["slug"])}">{h(x["ad"])}</a></li>' for x in HIZMETLER if x["slug"] != s["slug"])}</ul></div></aside>
</div></section>
{adimlar()}
{ilce_izgara()}
{sss_html(s["sss"], f"{s['ad']} hakkında sorular")}'''
    sayfa(s["slug"], f"{s['ad']} Mersin | {FIRMA['ad']}", f"{s['ozet']} Mersin'in 13 ilçesinde. {TELG}",
          govde, [krm_ld, sss_ld(s["sss"])], aktif="hizmetler", oncelik="0.8", gorsel=s["foto"])


def ilce_sayfasi(i):
    krm, krm_ld = kirinti([("İlçeler", "mersin-ilceleri"), (f"{i['ad']} hurdacı", None)])
    g_ad, g_m = GRUP_METIN[i["grup"]]
    yer = "".join(f"<li>{h(y)}</li>" for y in i["yerler"])
    komsu = [x for x in ILCELER if x["slug"] != i["slug"] and (x["grup"] == i["grup"] or x["grup"] == "merkez")][:6]
    komsu_l = "".join(f'<li><a href="{url(x["slug"])}">{h(x["ad"])} hurdacı</a></li>' for x in komsu)
    tur_satir = "".join(f'<li><a href="{url(t["slug"])}"><span class="tk-ts__i">{ikon(t["ikon"])}</span><span>{h(i["ad"])}\'da {h(t["kisa"].lower())} hurda</span>{S_SAG}</a></li>'
                        .replace("'da ", ek_da(i["ad"]) + " ") for t in TURLER)
    sss = [(f"{i['ad']}'e ne zaman gelebiliyorsunuz?".replace("'e ", ek_e(i["ad"]) + " "), g_m + " Gün ve saati telefonda birlikte belirliyoruz."),
           (f"{i['ad']}'da hangi hurdaları alıyorsunuz?".replace("'da ", ek_da(i["ad"]) + " "), "Demir, bakır, alüminyum, sarı, paslanmaz, kablo, akü, beyaz eşya, klima-kombi ve karışık metal hurdaları alıyoruz."),
           ("Fiyat bilgisi alabilir miyim?", "Fotoğraf gönderirseniz telefonda yaklaşık bilgi veririz. Kesin değerlendirme hurda görülüp tartıldıktan sonra yapılır; sabit fiyat listesi yayınlamıyoruz.")]
    baslik_ad = f"{i['ad']} Hurdacı"
    govde = f'''{sayfa_bas(g_ad, h(baslik_ad) + " – Adresten Hurda Alımı", f"{i['ad']} ilçesinde evden, iş yerinden ve şantiyeden demir, bakır, alüminyum, kablo ve beyaz eşya hurdası alıyoruz.", None, krm=krm)}
<section class="tk-blok"><div class="tk-kap tk-icerik">
<article class="tk-yazi">
<h2>{h(i["ad"])}'da hurda alımı</h2>
<p>{h(i["metin"])}</p>
<h2>{h(i["ad"])}'da hurda nereden çıkıyor?</h2>
<p>{h(i["kaynak"])}</p>
<h3>Gittiğimiz yerlerden bazıları</h3>
<ul class="tk-cipler tk-cipler--duz">{yer}</ul>
<p class="tk-kucuk">Liste örnektir; {h(i["ad"])} ilçesinin tüm mahalle ve köylerine geliyoruz.</p>
<div class="tk-not tk-not--{i["grup"]}"><b>{h(g_ad)}:</b> {h(g_m)}</div>
<h2>{h(i["ad"])}'da aldığımız hurda türleri</h2>
<ul class="tk-ts">{tur_satir}</ul>
</article>
<aside class="tk-yan">
<div class="tk-yan__k tk-yan__k--koyu"><h3>{h(i["ad"])}'dan arayın</h3><p>Adresinizi ve hurdanın ne olduğunu söyleyin, size gelelim.</p>{ara(yer="yan")}{wa(yer="yan")}</div>
<div class="tk-yan__k"><h3>Yakındaki ilçeler</h3><ul class="tk-liste">{komsu_l}</ul></div>
<div class="tk-yan__k"><h3>Adresimiz</h3><p>{h(ADRES_TAM)}</p><a class="tk-metin-l" href="{HARITA}" target="_blank" rel="noopener">Haritada aç {S_SAG}</a></div>
</aside></div></section>
{adimlar(f"{i['ad']}'da hurda satışı nasıl olur?".replace("'da ", ek_da(i["ad"]) + " "))}
{sss_html(sss, f"{i['ad']} hurda alımı hakkında sorular")}'''
    govde = govde.replace(f"{h(i['ad'])}'da ", f"{h(i['ad'])}{ek_da(i['ad'])} ").replace(f"{h(i['ad'])}'dan ", f"{h(i['ad'])}{ek_dan(i['ad'])} ")
    sayfa(i["slug"], f"{i['ad']} Hurdacı | Mersin {i['ad']} Hurda Alımı – {FIRMA['ad']}",
          f"{i['ad']} hurdacı: evden ve iş yerinden demir, bakır, alüminyum, kablo, akü ve beyaz eşya hurdası alımı. {FIRMA['ad']}, {TELG}",
          govde, [krm_ld, sss_ld(sss)], aktif="mersin-ilceleri", oncelik="0.8")


# Türkçe ek uyumu (bulunma / ayrılma / yönelme)
KALIN = set("aıou")
INCE = set("eiöü")
SERT = set("çfhkpsştÇFHKPSŞT")

def _son_unlu(s):
    for c in reversed(s.lower()):
        if c in KALIN or c in INCE:
            return c
    return "a"

def ek_da(s):
    u = "a" if _son_unlu(s) in KALIN else "e"
    d = "t" if s[-1] in SERT else "d"
    return f"'{d}{u}"

def ek_dan(s):
    return ek_da(s) + "n"

def ek_e(s):
    u = "a" if _son_unlu(s) in KALIN else "e"
    y = "y" if s[-1].lower() in KALIN | INCE else ""
    return f"'{y}{u}"


def rehber_sayfasi(r):
    krm, krm_ld = kirinti([("Rehber", "rehber"), (r["baslik"], None)])
    bol = "".join(f"<h2>{h(a)}</h2><p>{h(m)}</p>" for a, m in r["bolumler"])
    icindekiler = "".join(f"<li>{h(a)}</li>" for a, _ in r["bolumler"])
    diger = [x for x in REHBER if x["slug"] != r["slug"]]
    art = {"@type": "Article", "headline": r["baslik"], "description": r["ozet"], "inLanguage": "tr-TR",
           "author": {"@id": ALAN + "/#isletme"}, "publisher": {"@id": ALAN + "/#isletme"},
           "datePublished": "2026-12-12", "dateModified": BUGUN, "mainEntityOfPage": ALAN + url("rehber/" + r["slug"])}
    govde = f'''{sayfa_bas("Hurda rehberi", h(r["baslik"]), r["ozet"], None, butonlar=False, krm=krm)}
<section class="tk-blok"><div class="tk-kap tk-icerik">
<article class="tk-yazi"><div class="tk-ic"><b>Bu yazıda</b><ol>{icindekiler}</ol></div>{bol}
<div class="tk-not"><b>Satmaya hazır mısınız?</b> Mersin'in her ilçesinde adresten hurda alıyoruz. <a href="tel:{TEL}" data-olay="arama_tiklama" data-yer="rehber_not">{h(TELG)}</a> numarasını arayabilir ya da <a href="{WA}" target="_blank" rel="noopener" data-olay="whatsapp_tiklama" data-yer="rehber_not">WhatsApp'tan fotoğraf</a> gönderebilirsiniz.</div></article>
<aside class="tk-yan"><div class="tk-yan__k tk-yan__k--koyu"><h3>Hurdanızı adresten alalım</h3><p>Mersin'in 13 ilçesine geliyoruz.</p>{ara(yer="yan")}{wa(yer="yan")}</div>
<div class="tk-yan__k"><h3>Diğer yazılar</h3><ul class="tk-liste">{"".join(f'<li><a href="{url("rehber/" + x["slug"])}">{h(x["baslik"])}</a></li>' for x in diger)}</ul></div></aside>
</div></section>'''
    sayfa("rehber/" + r["slug"], f"{r['baslik']} | {FIRMA['ad']}", r["ozet"], govde, [krm_ld, art], aktif="rehber", oncelik="0.6")


def merkez_sayfalar():
    # hurda türleri
    krm, kl = kirinti([("Hurda Türleri", None)])
    sayfa("hurda-turleri", f"Hurda Türleri – Aldığımız Metaller | {FIRMA['ad']} Mersin",
          "Demir, bakır, alüminyum, sarı, paslanmaz, kablo, akü, beyaz eşya, klima-kombi ve karışık metal hurda alımı. Mersin geneli adresten alım.",
          sayfa_bas("Hurda türleri", "Aldığımız hurda türleri", "Mersin'de evden, iş yerinden ve şantiyeden aldığımız metal hurdaların tamamı. Her türün sayfasında neleri kapsadığını ve nasıl ayrılacağını anlattık.", "dokum", "Döküm ve demir hurda parçaları (temsili görsel)", krm=krm)
          + tur_kartlari(TURLER, "10 hurda türü", "Aynı yükte farklı türler varsa hepsini birlikte alıyoruz.") + adimlar(),
          [kl], aktif="hurda-turleri", oncelik="0.9", gorsel="dokum")
    # hizmetler
    krm, kl = kirinti([("Hizmetler", None)])
    sayfa("hizmetler", f"Hurda Alım Hizmetleri Mersin | {FIRMA['ad']}",
          "Evden hurda alımı, iş yeri ve fabrika hurdası, şantiye hurdası ve sera hurdası alımı. Mersin'in 13 ilçesinde adresten alım.",
          sayfa_bas("Hizmetler", "Hurda alım hizmetlerimiz", "Hurdanın nereden çıktığına göre araç, ekip ve zamanlamayı farklı planlıyoruz.", "fabrika", "Hurda sahasında yükleme makinesi (temsili görsel)", krm=krm)
          + hizmet_kartlari("Dört farklı hizmet") + ilce_izgara(),
          [kl], aktif="hizmetler", oncelik="0.9", gorsel="fabrika")
    # ilçeler
    krm, kl = kirinti([("İlçeler", None)])
    sayfa("mersin-ilceleri", f"Mersin İlçeleri Hurda Alımı – 13 İlçe | {FIRMA['ad']}",
          "Akdeniz, Toroslar, Yenişehir, Mezitli, Tarsus, Erdemli, Silifke, Mut, Anamur, Bozyazı, Aydıncık, Gülnar ve Çamlıyayla'da adresten hurda alımı.",
          sayfa_bas("Hizmet bölgeleri", "Mersin'in 13 ilçesinde hurda alımı", "Toroslar'daki adresimizden merkez ilçelere çoğu zaman aynı gün, uzak ilçelere planlı günlerde geliyoruz.", None, krm=krm)
          + ilce_izgara("İlçenizi seçin") + adimlar(),
          [kl], aktif="mersin-ilceleri", oncelik="0.9")
    # rehber
    krm, kl = kirinti([("Rehber", None)])
    sayfa("rehber", f"Hurda Rehberi – Ayırma, Saklama, Fiyat | {FIRMA['ad']}",
          "Hurda satmadan önce bilinmesi gerekenler, bakır-sarı ayrımı, paslanmaz testi, akü saklama ve hurda fiyatlarını etkileyen etkenler.",
          sayfa_bas("Rehber", "Hurda rehberi", "Hurdanızı daha doğru ayırmanız ve satmanız için hazırladığımız kısa yazılar.", None, butonlar=False, krm=krm)
          + rehber_kartlari(REHBER, "Tüm yazılar"),
          [kl], aktif="rehber", oncelik="0.7")
    # sss
    krm, kl = kirinti([("Sık Sorulan Sorular", None)])
    sayfa("sss", f"Sık Sorulan Sorular – Hurda Alımı Mersin | {FIRMA['ad']}",
          "Hangi hurdaları alıyorsunuz, hangi ilçelere geliyorsunuz, fiyat nasıl belirleniyor? Mersin hurda alımı hakkında sık sorulan sorular.",
          sayfa_bas("SSS", "Sık sorulan sorular", "Hurda alımı hakkında en çok sorulan soruları yanıtladık. Bulamadığınız bir şey varsa arayın.", None, krm=krm)
          + sss_html(SSS, "Tüm sorular"),
          [kl, sss_ld(SSS)], aktif="sss", oncelik="0.7")
    # hakkımızda
    krm, kl = kirinti([("Hakkımızda", None)])
    gv = f'''{sayfa_bas("Hakkımızda", "Tekbir Hurdacılık", "Toroslar'dan Mersin'in tamamına hurda alımı yapan yerel bir işletmeyiz.", "evden", "Hurdaya ayrılmış eski ev aletleri (temsili görsel)", krm=krm)}
<section class="tk-blok"><div class="tk-kap tk-kap--dar tk-yazi">
<h2>Kimiz?</h2>
<p>Tekbir Hurdacılık, Mersin'in Toroslar ilçesinde, Yalınayak Mahallesi Mareşal Fevzi Çakmak Caddesi üzerinde faaliyet gösteren bir hurda alım işletmesidir. Evlerden, iş yerlerinden, şantiyelerden ve seralardan çıkan metal hurdaları adresten alıyor, türlerine göre ayırarak geri dönüşüme kazandırıyoruz.</p>
<h2>Nasıl çalışıyoruz?</h2>
<p>Bizim için iyi bir hurda alımı, telefonda başlayan açık bir konuşmayla olur. Hurdanın ne olduğunu, ne kadar olduğunu ve nerede olduğunu öğreniyoruz; mümkünse fotoğrafla görüyoruz. Ardından doğru araçla geliyor, yüklemeyi yapıyor, hurdayı türlerine göre ayırıp tartıyoruz.</p>
<p>Metal fiyatları sık değiştiği için sitemizde sabit fiyat listesi yayınlamıyoruz. Güncel bilgi için bizi aramanız yeterli.</p>
<h2>Hizmet bölgemiz</h2>
<p>Mersin'in 13 ilçesinin tamamına hizmet veriyoruz: Akdeniz, Toroslar, Yenişehir ve Mezitli gibi merkez ilçelere çoğu zaman aynı gün; Tarsus ve Erdemli'ye düzenli olarak; Silifke, Mut, Anamur, Bozyazı, Aydıncık, Gülnar ve Çamlıyayla'ya ise önceden planlanan günlerde gidiyoruz.</p>
<h2>Geri dönüşüm neden önemli?</h2>
<p>Metaller defalarca eritilip yeniden kullanılabilir. Hurda metalin geri dönüşümü, yeni maden çıkarılmasına göre çok daha az enerji harcar ve atıkların doğaya karışmasını önler. Akü gibi tehlikeli atıkların doğru yere ulaşması ise toprak ve su kaynaklarını korur.</p>
</div></section>{adimlar()}'''
    sayfa("hakkimizda", f"Hakkımızda | {FIRMA['ad']} – Toroslar, Mersin", "Tekbir Hurdacılık; Toroslar Yalınayak'tan Mersin'in 13 ilçesine adresten metal hurda alımı yapan yerel işletme.",
          gv, [kl], aktif="", oncelik="0.5", gorsel="evden")
    # iletişim
    krm, kl = kirinti([("İletişim", None)])
    harita = "https://maps.google.com/maps?q=" + quote(f"{FIRMA['sokak']}, {FIRMA['ilce']}, {FIRMA['il']}") + "&z=15&output=embed"
    gv = f'''{sayfa_bas("İletişim", "İletişim", "Hurda satmak için arayın, WhatsApp'tan yazın ya da adresimize uğrayın.", None, krm=krm)}
<section class="tk-blok"><div class="tk-kap tk-ilet">
<div class="tk-ilet__k"><span class="tk-ilet__i">{S_TEL}</span><h2>Telefon</h2><p><a href="tel:{TEL}" data-olay="arama_tiklama" data-yer="iletisim">{h(TELG)}</a></p></div>
<div class="tk-ilet__k"><span class="tk-ilet__i tk-ilet__i--wa">{S_WA}</span><h2>WhatsApp</h2><p><a href="{WA}" target="_blank" rel="noopener" data-olay="whatsapp_tiklama" data-yer="iletisim">{h(TELG)}</a></p><small>Fotoğraf ve konum gönderebilirsiniz.</small></div>
<div class="tk-ilet__k"><span class="tk-ilet__i">{S_KONUM}</span><h2>Adres</h2><address>{h(FIRMA["sokak"])}<br>{h(FIRMA["ilce"])} / {h(FIRMA["il"])}</address><a class="tk-metin-l" href="{HARITA}" target="_blank" rel="noopener">Yol tarifi al {S_SAG}</a></div>
</div>
<div class="tk-kap"><div class="tk-harita" data-src="{h(harita)}"><button type="button" class="tk-btn tk-btn--cizgi">Haritayı göster</button><p>Harita, tıkladığınızda Google Haritalar'dan yüklenir.</p></div></div></section>'''
    sayfa("iletisim", f"İletişim | {FIRMA['ad']} – {TELG}", f"Tekbir Hurdacılık iletişim: {TELG}, {ADRES_TAM}. Mersin'in 13 ilçesinde adresten hurda alımı.",
          gv, [kl], aktif="iletisim", oncelik="0.6")
    # gizlilik
    krm, kl = kirinti([("Gizlilik ve Çerezler", None)])
    gv = f'''{sayfa_bas("Yasal", "Gizlilik ve çerez bilgilendirmesi", "Bu sitede hangi verilerin nasıl işlendiğine dair kısa bilgilendirme.", None, butonlar=False, krm=krm)}
<section class="tk-blok"><div class="tk-kap tk-kap--dar tk-yazi">
<h2>Veri sorumlusu</h2><p>{h(FIRMA["ad"])}, {h(ADRES_TAM)}. İletişim: {h(TELG)}.</p>
<h2>Hangi veriler işlenir?</h2><p>Sitede form bulunmaz. Bizi telefonla aradığınızda ya da WhatsApp'tan yazdığınızda paylaştığınız ad, telefon, adres ve fotoğraflar yalnızca hurda alımını planlamak ve gerçekleştirmek için kullanılır, üçüncü kişilerle reklam amacıyla paylaşılmaz.</p>
<h2>Çerezler ve ölçüm</h2><p>Sitenin nasıl kullanıldığını anlamak ve reklamlarımızın etkisini ölçmek amacıyla Google Analytics, Google Ads ve Google Etiket Yöneticisi gibi araçlar kullanılabilir. Bu araçlar tarayıcınıza çerez yerleştirebilir ve sayfa görüntüleme, arama veya WhatsApp düğmesine tıklama gibi anonim kullanım verilerini toplayabilir. Çerezleri tarayıcı ayarlarınızdan silebilir veya engelleyebilirsiniz.</p>
<h2>Haklarınız</h2><p>6698 sayılı Kişisel Verilerin Korunması Kanunu kapsamında verilerinizle ilgili bilgi talep etme, düzeltilmesini veya silinmesini isteme haklarına sahipsiniz. Talepleriniz için yukarıdaki iletişim bilgilerinden bize ulaşabilirsiniz.</p>
</div></section>'''
    sayfa("gizlilik", f"Gizlilik ve Çerezler | {FIRMA['ad']}", "Tekbir Hurdacılık web sitesi gizlilik, kişisel veriler ve çerez bilgilendirmesi.", gv, [kl], oncelik="0.2")
    # 404
    gv = f'''<section class="tk-sb"><div class="tk-kap"><div class="tk-sb__ic"><div class="tk-sb__y"><span class="tk-rozet">404</span><h1>Aradığınız sayfa bulunamadı</h1>
<p class="tk-sb__p">Sayfa taşınmış ya da kaldırılmış olabilir. Ana sayfaya dönebilir veya bizi doğrudan arayabilirsiniz.</p>
<div class="tk-sb__b"><a class="tk-btn tk-btn--cizgi" href="/">Ana sayfa</a>{ara(yer="404")}</div></div></div></div></section>'''
    sayfa("404", f"Sayfa bulunamadı | {FIRMA['ad']}", "Aradığınız sayfa bulunamadı.", gv, robots="noindex, follow")


# ------------------------------------------------------------------ çalıştır
def temizle():
    for p in KOK.iterdir():
        if p.name in KORU:
            continue
        if p.is_dir():
            shutil.rmtree(p)
        else:
            p.unlink()


def main():
    temizle()
    gorselleri_hazirla()
    shutil.copytree(KAY / "font", KOK / "font")
    shutil.copy(KAY / "tk.css", KOK / "tk.css")
    shutil.copy(KAY / "tk.js", KOK / "tk.js")
    (KOK / "favicon.svg").write_text(LOGO_SVG.replace('class="tk-mark" ', 'xmlns="http://www.w3.org/2000/svg" '), encoding="utf-8")
    ana_sayfa()
    for t in TURLER:
        tur_sayfasi(t)
    for s in HIZMETLER:
        hizmet_sayfasi(s)
    for i in ILCELER:
        ilce_sayfasi(i)
    for r in REHBER:
        rehber_sayfasi(r)
    merkez_sayfalar()
    sm = "".join(f"<url><loc>{ALAN}{y}</loc><lastmod>{BUGUN}</lastmod><priority>{o}</priority></url>" for y, o in SAYFALAR)
    (KOK / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n', encoding="utf-8")
    (KOK / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {ALAN}/sitemap.xml\n", encoding="utf-8")
    (KOK / "CNAME").write_text(ALAN.split("//")[1] + "\n", encoding="utf-8")
    (KOK / ".nojekyll").write_text("", encoding="utf-8")
    print(f"{len(SAYFALAR)} sayfa (+404), {len(FOTO)} görsel")


if __name__ == "__main__":
    main()
