"""Merge raw provider price files into data/prices.json for the site.

Usage:  python scripts/build_data.py
AvalAI is pulled live from its public endpoint (pass --offline to use data/raw/avalai.json).
Prices stay in each provider's own currency (USD or Toman) per 1M tokens; see CURRENCY.
"""
import json, re, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"

def norm(mid: str) -> str:
    mid = mid.lower().split("/")[-1]
    mid = re.sub(r"-it$", "", mid)
    mid = mid.replace(".", "-")
    aliases = {
        "claude-sonnet-4-5": "claude-sonnet-4-5",
        "gemma-3-27b": "gemma-3-27b",
        "deepseek-flash": "deepseek-v4-1-flash",
        "deepseek-v4-1-flash-1017": "deepseek-v4-1-flash",
    }
    return aliases.get(mid, mid)

FAMILY = [
    ("gpt-image", "image"), ("gpt-", "openai"), ("o1", "openai"), ("o3", "openai"), ("o4", "openai"),
    ("claude", "anthropic"), ("gemini", "google"), ("gemma", "google"), ("grok", "xai"),
    ("deepseek", "deepseek"), ("qwen", "qwen"), ("glm", "zai"), ("kimi", "moonshot"),
    ("llama", "meta"), ("muse", "meta"), ("mimo", "xiaomi"), ("minimax", "minimax"),
    ("mistral", "mistral"), ("sonar", "perplexity"),
]

def family(mid):
    for p, f in FAMILY:
        if mid.startswith(p):
            return f
    return "other"

def load_avalai(offline: bool):
    path = RAW / "avalai.json"
    if not offline:
        req = urllib.request.Request("https://api.avalai.ir/public/models", headers={"User-Agent": "aimeter-bot"})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = json.load(r)
        compact = {}
        for m in data["data"]:
            p = m.get("pricing") or {}
            if m.get("mode") != "chat" or "input" not in p or "output" not in p:
                continue
            row = [p["input"], p["output"]]
            if p.get("cached_input") is not None:
                row.append(p["cached_input"])
            compact[m["id"]] = row
        path.write_text(json.dumps(compact, ensure_ascii=False), encoding="utf-8")
    return json.loads(path.read_text(encoding="utf-8"))

CURRENCY = {"avalai": "usd", "liara": "usd", "gapgpt": "usd", "metis": "usd", "bananaai": "toman", "apx24": "toman", "hoosha": "toman", "arvan": "toman"}

def load_toman(name):
    d = json.loads((RAW / f"{name}.json").read_text(encoding="utf-8"))
    d.pop("_note", None)
    return d

def main():
    offline = "--offline" in sys.argv
    sources = {
        "avalai": load_avalai(offline),
        "liara": json.loads((RAW / "liara.json").read_text(encoding="utf-8")),
        "gapgpt": json.loads((RAW / "gapgpt.json").read_text(encoding="utf-8")),
        "metis": {k: [v["i"], v["o"]] + ([v["c"]] if "c" in v else [])
                  for k, v in json.loads((RAW / "metis.json").read_text(encoding="utf-8")).items()
                  if "i" in v and "o" in v},
        "bananaai": load_toman("bananaai"),
        "apx24": load_toman("apx24"),
        "hoosha": load_toman("hoosha"),
        "arvan": load_toman("arvan"),
    }
    models = {}
    for prov, rows in sources.items():
        for raw_id, vals in rows.items():
            mid = norm(raw_id)
            if any(x in mid for x in ("embedding", "tts", "whisper", "transcribe", "rerank", "moderation")):
                continue
            m = models.setdefault(mid, {"id": mid, "family": family(mid), "p": {}})
            if prov in m["p"]:
                continue  # keep the first (base) entry
            m["p"][prov] = vals
    out = sorted(models.values(), key=lambda m: (-len(m["p"]), m["family"], m["id"]))
    (ROOT / "data" / "prices.json").write_text(
        json.dumps({"updated": "1405-09-08", "currency": CURRENCY, "models": out}, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8")
    shared = sum(1 for m in out if len(m["p"]) >= 2)
    print(f"{len(out)} models, {shared} offered by 2+ providers")
    for prov in sources:
        print(prov, sum(1 for m in out if prov in m["p"]))

if __name__ == "__main__":
    main()
