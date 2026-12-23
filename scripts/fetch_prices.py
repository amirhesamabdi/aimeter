"""Fetch current per-model prices from each provider's public pricing source into data/raw/*.json.

Usage: python scripts/fetch_prices.py [--stale HOURS] [provider ...]
With --stale, only providers not successfully checked in the last HOURS are fetched.
A provider that fails, or returns far fewer models than last time, keeps its previous file.
ArvanCloud (bot challenge) and Hoosha (client-rendered) are updated by hand.
Writes data/meta.json with the last successful check time of each provider.
"""
import html, json, re, statistics, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
META = ROOT / "data" / "meta.json"
FX_FILE = ROOT / "data" / "fx.json"  # USD rate each provider itself charges, where published
FX = {}
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36 aimeter"
FA_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٬,", "0123456789  ")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/json,*/*"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.read().decode("utf-8", errors="replace")
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2)


def num(s):
    s = s.translate(FA_DIGITS).replace(" ", "").replace("$", "").replace("٫", ".")
    return float(s) if re.fullmatch(r"\d+(\.\d+)?", s) else None


def avalai():
    d = json.loads(get("https://api.avalai.ir/public/models"))
    out = {}
    for m in d["data"]:
        p = m.get("pricing") or {}
        if m.get("mode") == "chat" and "input" in p and "output" in p:
            out[m["id"]] = [p["input"], p["output"]] + ([p["cached_input"]] if p.get("cached_input") is not None else [])
    return out


def metis():
    d = json.loads(get("https://api.metisai.ir/api/v1/meta/providers/pricing"))
    out = {}
    for m in d.get("llm", []):
        pr = (m.get("pricingRules") or {}).get("params") or {}
        i, o = pr.get("input_token", m.get("inputTokenUnitIncome")), pr.get("output_token", m.get("outputTokenUnitIncome"))
        if not i or o is None:
            continue
        row = [round(i * 1e6, 6), round(o * 1e6, 6)]
        if pr.get("cached_input_token"):
            row.append(round(pr["cached_input_token"] * 1e6, 6))
        out.setdefault(m["model"].split("/")[-1], row)
    return out


def liara():
    s = get("https://liara.ir/products/ai/")
    out = {}
    for m in re.finditer(r'<p class="id">([^<]+)</p>(.*?)</a>', s, re.S):
        prices = re.findall(r'<span class="label">([^<]*)</span><b>([^<]*)</b>', m.group(2))
        text = [num(v) for lab, v in prices if "متن" in lab]
        if len(text) >= 2 and text[0] is not None and text[1] is not None:
            out[html.unescape(m.group(1))] = text[:2]
    return out


def gapgpt():
    s = get("https://gapgpt.ir/platform-v2/pricing")
    out = {}
    for mid, _vendor, i, c, o in re.findall(r"<tr><td>([^<]+)</td><td>([^<]*)</td><td>([^<]*)</td><td>([^<]*)</td><td>([^<]*)</td>", s):
        iv, cv, ov = num(i), num(c), num(o)
        if iv is not None and ov is not None and "$" in i:
            out.setdefault(mid.strip(), [iv, ov] + ([cv] if cv is not None else []))
    return out


ROUTE = re.compile(r"-(reserve|last-resort|abliterated|offer|pack)$")


def apx24():
    s = get("https://apx24.ir/pricing")
    rows, fx = [], []
    for tr in re.split(r"<tr[ >]", s):  # one table row at a time; each price cell holds toman and USD
        m = re.search(r'href="/models/([^"]+)"', tr)
        cells = re.findall(r'data-price-toman="true"[^>]*>([^<]*)</span>(?:<bdi[^>]*>\$([\d.,]+)</bdi>)?', tr)
        if not m or len(cells) < 2:
            continue
        tomans = [num(c[0]) for c in cells[:3]]
        rows.append((m.group(1), tomans[0], tomans[1], tomans[2] if len(tomans) > 2 else None))
        if tomans[1] and cells[1][1] and float(cells[1][1].replace(",", "")) > 1:
            fx.append(tomans[1] / float(cells[1][1].replace(",", "")))
    if fx:
        FX["apx24"] = round(statistics.median(fx) / 100) * 100
    out = {}
    # plain ids first, so "-plus" variants only fill gaps; "-offer" packages need their own key
    for mid, iv, ov, cv in sorted(rows, key=lambda r: r[0].endswith("-plus")):
        mid = re.sub(r"-plus$", "", mid)
        if ROUTE.search(mid) or iv is None or ov is None:
            continue
        out.setdefault(mid, [iv, ov] + ([cv] if cv is not None else []))
    # dated snapshots (e.g. -0813) only when the base id is missing
    for k in [k for k in out if re.search(r"-\d{4}$", k)]:
        base = re.sub(r"-\d{4}$", "", k)
        if base in out:
            del out[k]
        else:
            out[base] = out.pop(k)
    return out


def bananaai():
    s = get("https://api.bananaai.ir/pricing").replace('\\"', '"')
    out = {}
    for m in re.finditer(r'"id":"([^"]+)","object":"model","type":"chat".*?"rates":\[(.*?)\]', s, re.S):
        rates = {r[0].lower(): float(r[1]) for r in re.findall(r'"option":"([^"]+)","credits":([\d.]+)', m.group(2))}
        if "input" in rates and "output" in rates:
            row = [round(rates["input"] * 1000), round(rates["output"] * 1000)]
            if "cached input" in rates:
                row.append(round(rates["cached input"] * 1000))
            out.setdefault(m.group(1), row)
    return out


def oxygen():
    """Pay-as-you-go list, converted with the provider's own USD rate."""
    d = json.loads(get("https://oxy-gen.ir/api/payg/models"))
    fx = d["fx_rate_irt_per_usd"]
    FX["oxygen"] = fx
    out = {}
    for m in d["models"]:
        mid = re.sub(r"-PAYG$", "", m["slug"], flags=re.I).lower()
        if not m.get("available", True) or "uncensored" in mid:
            continue
        row = [round(m["sell_input_per_1m_usd"] * fx), round(m["sell_output_per_1m_usd"] * fx)]
        if m.get("sell_cached_per_1m_usd"):
            row.append(round(m["sell_cached_per_1m_usd"] * fx))
        out[mid] = row
    return out


FETCHERS = {"oxygen": oxygen, "avalai": avalai, "metis": metis, "liara": liara, "gapgpt": gapgpt, "apx24": apx24, "bananaai": bananaai}
NOTES = {"oxygen": "Toman per 1M tokens (USD price x provider's own rate). Source: https://oxy-gen.ir/router (PAYG models)",
         "bananaai": "Toman per 1M tokens (1 credit = 1000 Toman). Source: https://api.bananaai.ir/pricing",
         "apx24": "Toman per 1M tokens. Source: https://apx24.ir/pricing (standard routes)"}


def attempt(name):
    try:
        return FETCHERS[name](), None
    except Exception as e:  # network, block, layout change
        return None, e


def main():
    args = sys.argv[1:]
    stale = None
    if args[:1] == ["--stale"]:
        stale, args = float(args[1]), args[2:]
    names = args or list(FETCHERS)
    meta = json.loads(META.read_text(encoding="utf-8")) if META.exists() else {}
    if stale is not None:
        limit = datetime.now(timezone.utc) - timedelta(hours=stale)
        names = [n for n in names if n not in meta or datetime.fromisoformat(meta[n].replace("Z", "+00:00")) < limit]
        if not names:
            print("all providers are fresh")
            return
    with ThreadPoolExecutor(len(names)) as pool:
        results = dict(zip(names, pool.map(attempt, names)))
    failed = []
    for name in names:
        path = RAW / f"{name}.json"
        old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        old.pop("_note", None)
        new, err = results[name]
        if err is not None:
            print(f"[{name}] FAILED: {err}")
            failed.append(name)
            continue
        if len(new) < max(5, len(old) * 0.5):
            print(f"[{name}] only {len(new)} models (had {len(old)}); keeping old file")
            failed.append(name)
            continue
        if name == "metis":  # keep the site's raw format for metis
            data = {k: {"i": v[0], "o": v[1], **({"c": v[2]} if len(v) > 2 else {})} for k, v in new.items()}
        else:
            data = dict(new)
        if name in NOTES:
            data = {"_note": NOTES[name], **data}
        path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        meta[name] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        print(f"[{name}] {len(new)} models (had {len(old)})")
    fx = json.loads(FX_FILE.read_text(encoding="utf-8")) if FX_FILE.exists() else {}
    fx.update({k: v for k, v in FX.items() if k not in failed})
    FX_FILE.write_text(json.dumps(fx, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    META.write_text(json.dumps(meta, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    if failed and len(failed) == len(names):
        sys.exit("all fetchers failed")


if __name__ == "__main__":
    main()
