"""Read-only safety check for a Solana token: mint/freeze authority, transfer fee, Token-2022 extensions,
LP locked % and top-holder concentration."""
from .checks import Finding, Limits, Report, evaluate
from .sources import fetch_mint_account, fetch_rugcheck

__all__ = ["Finding", "Limits", "Report", "evaluate", "fetch_mint_account", "fetch_rugcheck", "check_token"]
__version__ = "0.1.0"


def check_token(mint: str, use_rpc: bool = True, limits: Limits = None) -> Report:
    """Fetch public data and evaluate. RPC is used for Token-2022 extensions and as a fallback if RugCheck fails."""
    rc = fetch_rugcheck(mint)
    acct = {}
    need_rpc = "_error" in rc or rc.get("tokenProgram") != "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"
    if use_rpc and need_rpc:
        acct = fetch_mint_account(mint)
    return evaluate(mint, rc, acct, limits)
