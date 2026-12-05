"""Read-only clients for public, key-less data. Only HTTP GET / read-only JSON-RPC calls. Nothing here can sign or trade."""
import json
import urllib.error
import urllib.request

RUGCHECK = "https://api.rugcheck.xyz/v1/tokens/{mint}/report"
SOLANA_RPC = "https://api.mainnet-beta.solana.com"
UA = {"User-Agent": "solana-token-safety-check/0.1 (read-only)"}


def _request(req, timeout):
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
        return {"_error": str(exc)}


def fetch_rugcheck(mint: str, timeout: float = 30.0) -> dict:
    """RugCheck's free public token report, or {"_error": ...}."""
    return _request(urllib.request.Request(RUGCHECK.format(mint=mint), headers=UA), timeout)


def fetch_mint_account(mint: str, rpc_url: str = SOLANA_RPC, timeout: float = 15.0) -> dict:
    """The mint account straight from a public Solana RPC node (read-only getAccountInfo), or {"_error": ...}.

    Returns {"program": "spl-token" | "spl-token-2022", "info": {...parsed mint...}}.
    """
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "getAccountInfo",
                       "params": [mint, {"encoding": "jsonParsed"}]}).encode()
    req = urllib.request.Request(rpc_url, data=body, headers={**UA, "Content-Type": "application/json"})
    out = _request(req, timeout)
    if "_error" in out:
        return out
    if "error" in out:
        return {"_error": str(out["error"])}
    value = (out.get("result") or {}).get("value")
    if not value:
        return {"_error": "account not found"}
    data = value.get("data") or {}
    if not isinstance(data, dict) or (data.get("parsed") or {}).get("type") != "mint":
        return {"_error": "address is not a token mint"}
    return {"program": data.get("program"), "info": data["parsed"].get("info") or {}}
