"""Merge data/raw/*.json into data/prices.json for the site.

Usage:  python scripts/build_data.py
Run scripts/fetch_prices.py first to refresh the raw files.
Prices stay in each provider's own currency (USD or Toman) per 1M tokens; see CURRENCY.
Each model also gets "s": providers whose price looks like a data error (far off that
provider's usual ratio to the official price); the site excludes them from "cheapest".
"""
import json, re, statistics
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
CURRENCY = {"avalai": "usd", "liara": "usd", "gapgpt": "usd", "metis": "usd",
            "bananaai": "toman", "apx24": "toman", "hoosha": "toman", "arvan": "toman", "oxygen": "toman"}
SKIP = ("embedding", "tts", "whisper", "transcribe", "rerank", "moderation", "jev", "decision")
ALIASES = {"deepseek-flash": "deepseek-v4-1-flash", "deepseek-v4-1-flash-1017": "deepseek-v4-1-flash",
           "kimi-3": "kimi-k3", "gemma3-27b": "gemma-3-27b", "chat-latest": "gpt-chat-latest",
           "deepseek-chat-v3-1": "deepseek-v3-1", "gpt-4o-mini-2024-07-18": None, "gpt-4o-2024-08-06": None}
FAMILY = [
    ("gpt-image", "image"), ("gpt-", "openai"), ("o1", "openai"), ("o3", "openai"), ("o4", "openai"),
    ("claude", "anthropic"), ("gemini", "google"), ("gemma", "google"), ("grok", "xai"),
    ("deepseek", "deepseek"), ("qwen", "qwen"), ("glm", "zai"), ("kimi", "moonshot"),
    ("llama", "meta"), ("muse", "meta"), ("mimo", "xiaomi"), ("minimax", "minimax"),
    ("mistral", "mistral"), ("pixtral", "mistral"), ("sonar", "perplexity"),
]


def norm(mid):
    mid = re.sub(r"-it$", "", mid.lower().split("/")[-1]).replace(".", "-")
    return ALIASES.get(mid, mid)


def family(mid):
    return next((f for p, f in FAMILY if mid.startswith(p)), "other")


def jalali(d):
    """Gregorian date -> 'YYYY-MM-DD' in the Solar Hijri calendar."""
    gy, gm, gd = d.year, d.month, d.day
    g_d_m = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    gy2 = gy + 1 if gm > 2 else gy
    days = 355666 + 365 * gy + (gy2 + 3) // 4 - (gy2 + 99) // 100 + (gy2 + 399) // 400 + gd + g_d_m[gm - 1]
    jy = -1595 + 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    jm = 1 + days // 31 if days < 186 else 7 + (days - 186) // 30
    jd = 1 + (days % 31 if days < 186 else (days - 186) % 30)
    return f"{jy:04d}-{jm:02d}-{jd:02d}"


def load(name):
    d = json.loads((RAW / f"{name}.json").read_text(encoding="utf-8"))
    d.pop("_note", None)
    if name == "metis":
        d = {k: [v["i"], v["o"]] + ([v["c"]] if "c" in v else []) for k, v in d.items() if "i" in v and "o" in v}
    return d


def main():
    rate = json.loads((ROOT / "data" / "rate.json").read_text(encoding="utf-8"))["usd"]
    models = {}
    for prov in CURRENCY:
        for raw_id, vals in load(prov).items():
            mid = norm(raw_id)
            if not mid or any(x in mid for x in SKIP) or len(vals) < 2 or vals[0] is None or vals[1] is None:
                continue
            m = models.setdefault(mid, {"id": mid, "family": family(mid), "p": {}})
            m["p"].setdefault(prov, vals)

    # official reference = AvalAI (0% fee) else Liara; blended cost = 3 input + 1 output
    def usd(prov, v):
        return v / rate if CURRENCY[prov] == "toman" else v

    def ratio(m, prov):
        ref = m["p"].get("avalai") or m["p"].get("liara")
        if not ref or prov not in m["p"] or not (ref[0] * 3 + ref[1]):
            return None
        v = m["p"][prov]
        return (usd(prov, v[0]) * 3 + usd(prov, v[1])) / (ref[0] * 3 + ref[1])

    typical = {}
    for prov in CURRENCY:
        rs = [r for m in models.values() if (r := ratio(m, prov))]
        typical[prov] = statistics.median(rs) if rs else 1
    for m in models.values():
        sus = []
        for prov in m["p"]:
            if prov == "avalai":
                continue
            r = ratio(m, prov)
            # discount resellers price each model very differently, so allow them a wider range
            low = 0.08 if typical[prov] < 0.5 else 0.35
            if r and (r / typical[prov] < low or r / max(typical[prov], 1) > 3):
                sus.append(prov)
        # if the reference itself is the odd one out, flag it instead
        if len(sus) >= 3 and "avalai" in m["p"]:
            sus = ["avalai"]
        if sus:
            m["s"] = sus

    out = sorted(models.values(), key=lambda m: (-len(m["p"]), m["family"], m["id"]))
    meta_path = ROOT / "data" / "meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    now = datetime.now(timezone.utc) + timedelta(hours=3, minutes=30)
    checked = {p: jalali(datetime.fromisoformat(t.replace("Z", "+00:00")) + timedelta(hours=3, minutes=30)) for p, t in meta.items()}
    fx_path = ROOT / "data" / "fx.json"
    fx = json.loads(fx_path.read_text(encoding="utf-8")) if fx_path.exists() else {}
    # the date shown on the site is the latest successful price check, not the build time
    data = {"updated": max(checked.values(), default=jalali(now)), "checked": checked, "fx": fx, "currency": CURRENCY,
            "typical": {k: round(v, 3) for k, v in typical.items()}, "models": out}
    (ROOT / "data" / "prices.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    flagged = [(m["id"], m["s"]) for m in out if "s" in m]
    print(f"{len(out)} models, {sum(1 for m in out if len(m['p']) >= 2)} shared, {len(flagged)} flagged")
    for f in flagged:
        print("  suspect:", f)
    print("typical ratio:", data["typical"])


if __name__ == "__main__":
    main()
