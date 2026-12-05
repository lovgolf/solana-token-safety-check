import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from token_safety import evaluate  # noqa: E402
from token_safety.checks import NULL_KEY, CLASSIC_PROGRAM  # noqa: E402


def lvl(rep, name):
    return next(f.level for f in rep.findings if f.name == name)


def rc(mint_auth=None, freeze=None, fee=0, fee_auth=NULL_KEY, markets=(), holders=(), known=None):
    return {"tokenProgram": CLASSIC_PROGRAM,
            "token": {"mintAuthority": mint_auth, "freezeAuthority": freeze, "isInitialized": True, "supply": 1000},
            "transferFee": {"pct": fee, "authority": fee_auth},
            "markets": list(markets), "knownAccounts": known or {},
            "topHolders": [{"address": f"a{i}", "owner": f"o{i}", "pct": p} for i, p in enumerate(holders)],
            "tokenMeta": {"name": "Test", "symbol": "TST"}}


def market(usd, locked_pct, lp_mint="LPMINT", pubkey="pool"):
    return {"pubkey": pubkey, "mintLP": lp_mint, "lp": {"baseUSD": usd / 2, "quoteUSD": usd / 2, "lpLockedPct": locked_pct}}


class Authorities(unittest.TestCase):
    def test_renounced(self):
        rep = evaluate("M", rc())
        self.assertEqual(lvl(rep, "mint_authority"), "ok")
        self.assertEqual(lvl(rep, "freeze_authority"), "ok")

    def test_set(self):
        rep = evaluate("M", rc(mint_auth="X", freeze="Y"))
        self.assertEqual(lvl(rep, "mint_authority"), "warn")
        self.assertEqual(lvl(rep, "freeze_authority"), "risk")

    def test_rpc_fallback_when_rugcheck_fails(self):
        acct = {"program": "spl-token", "info": {"mintAuthority": None, "freezeAuthority": "F"}}
        rep = evaluate("M", {"_error": "timeout"}, acct)
        self.assertEqual(lvl(rep, "mint_authority"), "ok")
        self.assertEqual(lvl(rep, "freeze_authority"), "risk")
        self.assertEqual(rep.sources, ["Solana RPC"])

    def test_no_data_is_not_safe(self):
        rep = evaluate("M", {"_error": "x"}, {"_error": "y"})
        self.assertTrue(all(f.level == "n/a" for f in rep.findings))


class FeesAndExtensions(unittest.TestCase):
    def test_fee_levels(self):
        self.assertEqual(lvl(evaluate("M", rc(fee=0)), "transfer_fee"), "ok")
        self.assertEqual(lvl(evaluate("M", rc(fee=1)), "transfer_fee"), "warn")
        self.assertEqual(lvl(evaluate("M", rc(fee=10)), "transfer_fee"), "risk")
        self.assertEqual(lvl(evaluate("M", rc(fee=0, fee_auth="A")), "transfer_fee"), "warn")

    def test_token2022_rpc(self):
        acct = {"program": "spl-token-2022", "info": {"mintAuthority": None, "freezeAuthority": None, "extensions": [
            {"extension": "transferFeeConfig", "state": {"newerTransferFee": {"transferFeeBasisPoints": 700},
                                                         "transferFeeConfigAuthority": None}},
            {"extension": "permanentDelegate", "state": {"delegate": "D"}}]}}
        rep = evaluate("M", {"_error": "x"}, acct)
        self.assertEqual(lvl(rep, "transfer_fee"), "risk")
        self.assertEqual(lvl(rep, "token_extensions"), "risk")

    def test_empty_hook_ignored(self):
        acct = {"program": "spl-token-2022", "info": {"extensions": [
            {"extension": "transferHook", "state": {"authority": "A", "programId": None}}]}}
        self.assertEqual(lvl(evaluate("M", {}, acct), "token_extensions"), "ok")


class LpLock(unittest.TestCase):
    def test_weighted(self):
        rep = evaluate("M", rc(markets=[market(900, 100, pubkey="p1"), market(100, 0, pubkey="p2")]))
        f = next(f for f in rep.findings if f.name == "lp_locked")
        self.assertAlmostEqual(f.value, 90.0)
        self.assertEqual(f.level, "ok")

    def test_unlocked_is_risk(self):
        self.assertEqual(lvl(evaluate("M", rc(markets=[market(1000, 10)])), "lp_locked"), "risk")

    def test_clmm_only_is_na(self):
        self.assertEqual(lvl(evaluate("M", rc(markets=[market(1000, 0, lp_mint=NULL_KEY)])), "lp_locked"), "n/a")


class Holders(unittest.TestCase):
    def test_pool_excluded(self):
        r = rc(markets=[market(1000, 100, pubkey="o0")], holders=[50, 3, 2])
        rep = evaluate("M", r)
        f = next(f for f in rep.findings if f.name == "top_holder")
        self.assertEqual(f.value, 3.0)
        self.assertEqual(f.level, "ok")

    def test_concentrated(self):
        rep = evaluate("M", rc(holders=[20, 10, 10, 5]))
        self.assertEqual(lvl(rep, "top_holder"), "risk")
        self.assertEqual(lvl(rep, "top10_holders"), "risk")


if __name__ == "__main__":
    unittest.main()
