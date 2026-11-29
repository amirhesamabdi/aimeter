"""Fetch the open-market USD→Toman rate from Arzbin's public MCP server and write data/rate.json.

Usage: python scripts/fetch_rate.py
Source: https://hub.arzbin.com/mcp (public, anonymous, rate-limited). Data: https://www.arzbin.com
"""
import json, sys, urllib.request
from datetime import datetime, timezone
from pathlib import Path

URL = "https://hub.arzbin.com/mcp"
OUT = Path(__file__).resolve().parent.parent / "data" / "rate.json"
HEADERS = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream", "User-Agent": "aimeter-rate/1.0"}


def rpc(payload, session=None):
    h = dict(HEADERS)
    if session:
        h["Mcp-Session-Id"] = session
    req = urllib.request.Request(URL, data=json.dumps(payload).encode(), headers=h, method="POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        sid = r.headers.get("Mcp-Session-Id") or session
        body = r.read().decode("utf-8")
    if "id" not in payload:
        return None, sid
    for line in body.splitlines():  # SSE or plain JSON
        line = line.strip()
        if line.startswith("data:"):
            line = line[5:].strip()
        if line.startswith("{"):
            msg = json.loads(line)
            if msg.get("id") == payload["id"]:
                if "error" in msg:
                    raise RuntimeError(msg["error"])
                return msg["result"], sid
    raise RuntimeError("no response: " + body[:300])


def main():
    _, sid = rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                  "params": {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "aimeter-rate", "version": "1"}}})
    rpc({"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
    res, _ = rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                  "params": {"name": "get_latest_fiat_rates", "arguments": {"codes": ["USD"]}}}, sid)
    data = res.get("structuredContent") or json.loads(res["content"][0]["text"])
    usd = next(d for d in data["data"] if d["code"] == "USD")
    buy, sell = int(usd["buy"]), int(usd["sell"])
    if not (50_000 < sell < 5_000_000):
        sys.exit(f"implausible rate: {sell}")
    out = {"usd": round((buy + sell) / 2), "buy": buy, "sell": sell,
           "at": data.get("generatedAtUtc") or datetime.now(timezone.utc).isoformat(),
           "source": "Arzbin", "url": usd.get("canonicalUrl", "https://www.arzbin.com/currency/usd-to-toman")}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"USD buy={buy} sell={sell} -> {out['usd']}")


if __name__ == "__main__":
    main()
