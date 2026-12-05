"""token-safety <MINT> [--json] [--no-rpc]. Read-only: fetches public data and prints a report."""
import argparse
import json
import sys

from . import check_token

ICON = {"ok": "[ ok ]", "warn": "[warn]", "risk": "[RISK]", "n/a": "[ n/a]"}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="token-safety", description="Read-only safety check for a Solana token mint.")
    ap.add_argument("mints", nargs="+", help="one or more token mint addresses")
    ap.add_argument("--json", action="store_true", help="print JSON")
    ap.add_argument("--no-rpc", action="store_true", help="do not call the public Solana RPC")
    a = ap.parse_args(argv)
    reports = [check_token(m, use_rpc=not a.no_rpc) for m in a.mints]
    if a.json:
        print(json.dumps([r.to_dict() for r in reports] if len(reports) > 1 else reports[0].to_dict(), indent=2))
        return 0
    for r in reports:
        label = f"{r.name} ({r.symbol})" if r.symbol else "unknown name"
        print(f"{label}  {r.mint}\nSummary: {r.summary}   data: {', '.join(r.sources) or 'none'}")
        for f in r.findings:
            print(f"  {ICON[f.level]} {f.name:<17} {f.detail}")
        print()
    print("Read-only check of public data. Not financial advice. No flags does not mean safe.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
