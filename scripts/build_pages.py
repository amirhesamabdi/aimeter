"""Generate static pages from data/prices.json:
  models/<id>/index.html  one SEO page per model offered by 2+ services
  go/<provider>/index.html redirect to the provider (referral link if set) so clicks show in CDN stats
  sitemap.xml
Usage: python scripts/build_pages.py   (after build_data.py)
"""
import html, json, re, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://aimeter.ir"
REPO = "https://github.com/amirhesamabdi/aimeter"

P = {  # name, official url
    "avalai": ("اول‌ای‌آی", "https://avalai.ir/"), "gapgpt": ("گپ‌جی‌پی‌تی", "https://gapgpt.ir/"),
    "liara": ("لیارا", "https://liara.ir/products/ai/"), "metis": ("متیس", "https://metisai.ir/"),
    "bananaai": ("بنانا", "https://api.bananaai.ir/"), "apx24": ("اپکس‌۲۴", "https://apx24.ir/"),
    "hoosha": ("هوشا", "https://hoosha.ai/"), "arvan": ("آروان‌کلاد", "https://www.arvancloud.ir/fa/products/aiaas/api"),
    "oxygen": ("اکسیژن", "https://oxy-gen.ir/"),
}
FAMILIES = {"openai": "OpenAI", "anthropic": "Anthropic", "google": "Google", "xai": "xAI", "deepseek": "DeepSeek",
            "qwen": "Qwen", "zai": "Zhipu", "moonshot": "Moonshot", "meta": "Meta", "xiaomi": "Xiaomi",
            "minimax": "MiniMax", "mistral": "Mistral", "perplexity": "Perplexity", "image": "تصویر", "other": "سایر"}
BRAND = {"gpt": "GPT", "deepseek": "DeepSeek", "glm": "GLM", "mimo": "MiMo", "minimax": "MiniMax", "qwen": "Qwen",
         "kimi": "Kimi", "llama": "Llama", "grok": "Grok", "claude": "Claude", "gemini": "Gemini", "gemma": "Gemma",
         "sonar": "Sonar", "mistral": "Mistral", "muse": "Muse"}
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def pretty(mid):
    out = []
    for w in mid.split("-"):
        if re.fullmatch(r"\d{1,2}", w) and out and re.search(r"\d$", out[-1]):
            out[-1] += "." + w
            continue
        m = re.match(r"^([a-z]+)(\d.*)$", w)
        if m and m.group(1) in BRAND:
            out.append(BRAND[m.group(1)] + m.group(2))
        else:
            out.append(BRAND.get(w) or (w.upper() if re.match(r"^v\d", w) else w[:1].upper() + w[1:]))
    return " ".join(out)


def fa_num(n):
    return f"{round(n):,}".replace(",", "٬").translate(FA)


def fa_toman(n):
    if n >= 1e6:
        return f"{n / 1e6:.2f}".rstrip("0").rstrip(".").replace(".", "٫").translate(FA) + " میلیون"
    return fa_num(n)


HEAD = """<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{site}/assets/og.png"><meta property="og:locale" content="fa_IR">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#060807" media="(prefers-color-scheme: dark)"><meta name="theme-color" content="#fafaf9" media="(prefers-color-scheme: light)">
<script>(()=>{{const t=localStorage.getItem("theme");if(t)document.documentElement.dataset.theme=t}})()</script>
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/Vazirmatn-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/style.css?v=20261223173525">
{ld}
</head>
<body>
<header class="top"><div class="wrap top-in">
<a class="brand" href="/"><svg viewBox="0 0 32 32" aria-hidden="true"><path d="M4 22a12 12 0 0 1 24 0" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"/><path d="M16 22l6-8" stroke="currentColor" stroke-width="3" stroke-linecap="round"/><circle cx="16" cy="22" r="2.5" fill="currentColor"/></svg><span>ای‌آی‌متر</span></a>
<nav><a href="/#calc">ماشین‌حساب</a><a href="/#table">جدول قیمت‌ها</a><a href="/models/">همهٔ مدل‌ها</a></nav>
</div></header>
<main>
"""


def footer(updated):
    return f"""</main>
<footer class="foot"><div class="wrap foot-in">
<div><p>ای‌آی‌متر قیمت‌ها را از صفحه‌های رسمی سرویس‌ها جمع می‌کند. آخرین به‌روزرسانی: {updated.replace('-', '/').translate(FA)}. مرجع نهایی سایت خود سرویس است.</p>
<p class="tiny">بعضی لینک‌ها لینک معرفی هستند؛ این موضوع روی ترتیب و اعداد اثری ندارد.</p></div>
<a class="gh" href="{REPO}" target="_blank" rel="noopener"><svg viewBox="0 0 16 16" aria-hidden="true"><path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg><span><b>کد منبع در گیت‌هاب</b><small>متن‌باز؛ پیشنهاد و گزارش اشکال خوش‌آمد است</small></span><span class="arrow" aria-hidden="true">←</span></a>
</div></footer>
</body>
</html>
"""


def main():
    d = json.loads((ROOT / "data" / "prices.json").read_text(encoding="utf-8"))
    rate = json.loads((ROOT / "data" / "rate.json").read_text(encoding="utf-8"))["usd"]
    refs = json.loads((ROOT / "data" / "referrals.json").read_text(encoding="utf-8"))
    cur, updated = d["currency"], d["updated"]

    def toman(m, p, k):
        v = m["p"].get(p)
        if not v or len(v) <= k or v[k] is None:
            return None
        return v[k] * rate if cur[p] == "usd" else v[k]

    # --- go/ redirects
    go = ROOT / "go"
    shutil.rmtree(go, ignore_errors=True)
    for p, (name, url) in P.items():
        target = refs.get(p) if str(refs.get(p, "")).startswith("https://") else url
        t = html.escape(target, quote=True)
        (go / p).mkdir(parents=True)
        (go / p / "index.html").write_text(
            f'<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="robots" content="noindex">'
            f'<meta http-equiv="refresh" content="0;url={t}"><title>{name}</title>'
            f'<script>location.replace({json.dumps(target)})</script></head>'
            f'<body><a href="{t}">ورود به {name}</a></body></html>\n', encoding="utf-8")

    # --- model pages
    mdir = ROOT / "models"
    shutil.rmtree(mdir, ignore_errors=True)
    pages = [m for m in d["models"] if len(m["p"]) >= 2 and m["family"] != "image"]
    by_family = {}
    for m in pages:
        by_family.setdefault(m["family"], []).append(m)
    for m in pages:
        name = pretty(m["id"])
        sus = set(m.get("s", []))
        rows = []
        for p in P:
            i, o, c = toman(m, p, 0), toman(m, p, 1), toman(m, p, 2)
            if i is None or o is None:
                continue
            rows.append({"p": p, "i": i, "o": o, "c": c, "b": i * 3 + o, "month": i * 10 + o * 2, "sus": p in sus})
        rows.sort(key=lambda r: (r["sus"], r["b"]))
        ok = [r for r in rows if not r["sus"]] or rows
        best, worst = ok[0], max(ok, key=lambda r: r["b"])
        save = round((1 - best["b"] / worst["b"]) * 100) if worst["b"] else 0
        url = f"{SITE}/models/{m['id']}/"
        title = f"قیمت API {name} در ایران | مقایسهٔ {fa_num(len(rows))} سرویس ایرانی"
        desc = (f"قیمت API مدل {name} در {fa_num(len(rows))} سرویس ایرانی به تومان. ارزان‌ترین: {P[best['p']][0]} با "
                f"{fa_toman(best['i'])} تومان برای هر میلیون توکن ورودی و {fa_toman(best['o'])} تومان برای خروجی.")
        faq = [
            (f"ارزان‌ترین سرویس ایرانی برای API {name} کدام است؟",
             f"در آخرین بررسی، {P[best['p']][0]} با {fa_toman(best['i'])} تومان برای هر میلیون توکن ورودی و {fa_toman(best['o'])} تومان برای هر میلیون توکن خروجی ارزان‌ترین بود."),
            (f"اختلاف قیمت {name} بین سرویس‌ها چقدر است؟",
             f"ارزان‌ترین سرویس حدود {fa_num(save)}٪ ارزان‌تر از گران‌ترین سرویس است (با فرض سه توکن ورودی به ازای هر توکن خروجی)."),
        ]
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "ای‌آی‌متر", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": "مدل‌ها", "item": SITE + "/models/"},
                {"@type": "ListItem", "position": 3, "name": name, "item": url}]},
            {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]}
        trs = []
        for idx, r in enumerate(rows):
            pn = P[r["p"]][0]
            badge = '<span class="flag" title="این عدد با قیمت معمول همین سرویس جور نیست؛ احتمالاً در سایت سرویس اشتباه درج شده">عدد مشکوک</span>' if r["sus"] else ""
            trs.append(f'<tr class="{"best" if r is best else ""}"><td class="svc"><a href="/go/{r["p"]}/" rel="sponsored noopener" target="_blank">{pn}</a>{badge}</td>'
                       f'<td class="num" data-label="ورودی">{fa_toman(r["i"])}</td><td class="num" data-label="خروجی">{fa_toman(r["o"])}</td>'
                       f'<td class="num" data-label="ورودی کش‌شده">{fa_toman(r["c"]) if r["c"] else "—"}</td><td class="num" data-label="هزینهٔ نمونهٔ ماهانه"><b>{fa_toman(r["month"])}</b></td></tr>')
        related = [x for x in by_family.get(m["family"], []) if x is not m][:12]
        body = f"""<section class="wrap page-hero">
<nav class="crumbs" aria-label="مسیر"><a href="/">ای‌آی‌متر</a><span>/</span><a href="/models/">مدل‌ها</a><span>/</span><span>{html.escape(name)}</span></nav>
<h1>قیمت <bdi>API {html.escape(name)}</bdi> در سرویس‌های ایرانی</h1>
<p class="lead">{desc}</p>
<div class="kpis">
<div class="kpi"><span>ارزان‌ترین</span><b>{P[best['p']][0]}</b></div>
<div class="kpi"><span>ورودی / میلیون توکن</span><b>{fa_toman(best['i'])} <small>تومان</small></b></div>
<div class="kpi"><span>خروجی / میلیون توکن</span><b>{fa_toman(best['o'])} <small>تومان</small></b></div>
<div class="kpi"><span>اختلاف ارزان‌ترین و گران‌ترین</span><b>{fa_num(save)}٪</b></div>
</div>
</section>
<section class="wrap block">
<h2>قیمت در هر سرویس</h2>
<p class="sub">قیمت به تومان برای هر یک میلیون توکن. «هزینهٔ نمونهٔ ماهانه» یعنی ۱۰ میلیون توکن ورودی و ۲ میلیون توکن خروجی. قیمت‌های دلاری با نرخ {fa_num(rate)} تومان تبدیل شده‌اند.</p>
<div class="table-wrap"><table class="model-table"><thead><tr><th>سرویس</th><th>ورودی</th><th>خروجی</th><th>ورودی کش‌شده</th><th>هزینهٔ نمونهٔ ماهانه</th></tr></thead><tbody>
{''.join(trs)}
</tbody></table></div>
<p class="cta" style="justify-content:flex-start"><a class="btn primary" href="/?model={m['id']}#calc">با مصرف خودم حساب کن <span aria-hidden="true">←</span></a><a class="btn ghost" href="/#table">جدول همهٔ مدل‌ها</a></p>
</section>
<section class="wrap block">
<h2>پرسش‌های رایج</h2>
{''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in faq)}
</section>
{f'<section class="wrap block"><h2>مدل‌های دیگر {FAMILIES.get(m["family"], "")}</h2><div class="chips">' + ''.join(f'<a class="chip" href="/models/{x["id"]}/">{html.escape(pretty(x["id"]))}</a>' for x in related) + '</div></section>' if related else ''}
"""
        out = mdir / m["id"]
        out.mkdir(parents=True)
        (out / "index.html").write_text(
            HEAD.format(title=html.escape(title), desc=html.escape(desc), url=url, site=SITE,
                        ld=f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>')
            + body + footer(updated), encoding="utf-8")

    # --- models index
    groups = "".join(
        f'<section class="wrap block"><h2>{FAMILIES.get(f, f)}</h2><div class="chips">'
        + "".join(f'<a class="chip" href="/models/{x["id"]}/">{html.escape(pretty(x["id"]))}</a>' for x in sorted(lst, key=lambda x: x["id"]))
        + "</div></section>" for f, lst in by_family.items())
    (mdir / "index.html").write_text(
        HEAD.format(title="قیمت API همهٔ مدل‌های هوش مصنوعی در ایران | ای‌آی‌متر",
                    desc="فهرست مدل‌هایی که در چند سرویس ایرانی عرضه می‌شوند، با صفحهٔ مقایسهٔ قیمت برای هر مدل.",
                    url=SITE + "/models/", site=SITE, ld="")
        + f'<section class="wrap page-hero"><h1>همهٔ مدل‌ها</h1><p class="lead">برای هر مدل صفحه‌ای جدا با قیمت آن در سرویس‌های ایرانی ساخته شده. {fa_num(len(pages))} مدل.</p></section>'
        + groups + footer(updated), encoding="utf-8")

    # --- sitemap
    today = __import__("datetime").date.today().isoformat()
    urls = [SITE + "/", SITE + "/models/"] + [f"{SITE}/models/{m['id']}/" for m in pages]
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    print(f"{len(pages)} model pages, {len(P)} redirects, sitemap {len(urls)} urls")


if __name__ == "__main__":
    main()
