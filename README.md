![banner](assets/banner.png)

# solana-token-safety-check

[![tests](https://github.com/lovgolf/solana-token-safety-check/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/lovgolf/solana-token-safety-check/actions/workflows/tests.yml) ![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)

Paste a Solana token mint, get the basic safety facts in plain words:

- **Mint authority**: can someone still print more tokens?
- **Freeze authority**: can someone freeze your tokens so you can't sell?
- **Transfer fee**: does every transfer quietly take a cut (Token-2022)?
- **Risky Token-2022 extensions**: permanent delegate, transfer hook, pausable, non-transferable, default-frozen accounts
- **LP locked %**: how much of the pool liquidity is locked or burned
- **Top-holder concentration**: largest holder and top 10, with pools and known program accounts removed

It uses [RugCheck's free public API](https://api.rugcheck.xyz/swagger/index.html) and, when needed, a read-only
`getAccountInfo` call to the public Solana RPC (used for Token-2022 extensions and as a fallback if RugCheck is down).
No API key, no wallet, no signing, no trading. Python standard library only.

## Quickstart

```bash
git clone https://github.com/lovgolf/solana-token-safety-check && cd solana-token-safety-check && python -m token_safety DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263
```

More:

```bash
python -m token_safety <MINT> [<MINT> ...]   # several at once
python -m token_safety <MINT> --json         # machine-readable
python -m token_safety <MINT> --no-rpc       # RugCheck only
python -m unittest discover -s tests -v      # offline tests
```

From Python:

```python
from token_safety import check_token
rep = check_token("DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263")
print(rep.summary)
for f in rep.findings:
    print(f.level, f.name, f.detail)
```

## Real output

USDC, BONK and JUP, run on 05 Dec 2026 10:48 IST. Numbers change every minute.

```text
USD Coin (USDC)  EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v
Summary: 1 risk, 1 warn, 2 ok, 3 not checked   data: RugCheck
  [warn] mint_authority    still set (BJE5MMbqXjVwjAF7oxwPYXnTXDyspzZyt4vwenNw5ruG): new tokens can be created at any time
  [RISK] freeze_authority  still set (7dGbd2QZcCKcTndnHcTL8q7SMVXAkp688NTQYwrRCrar): holders' tokens can be frozen so they cannot sell (normal for regulated stablecoins, a classic honeypot sign for memecoins)
  [ ok ] transfer_fee      0% fee on every transfer (from RugCheck)
  [ ok ] token_extensions  classic SPL token: no Token-2022 extensions
  [ n/a] lp_locked         RugCheck lists no pools for this token
  [ n/a] top_holder        holder data unavailable
  [ n/a] top10_holders     holder data unavailable

Bonk (Bonk)  DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263
Summary: 2 risk, 1 warn, 4 ok, 0 not checked   data: RugCheck
  [ ok ] mint_authority    renounced: nobody can create new tokens
  [ ok ] freeze_authority  renounced: nobody can freeze holders' tokens
  [ ok ] transfer_fee      0% fee on every transfer (from RugCheck)
  [ ok ] token_extensions  classic SPL token: no Token-2022 extensions
  [warn] lp_locked         83.6% of LP-token liquidity is locked or burned ($249,597 of $298,712; those pools are 28% of the $1,052,565 RugCheck sees)
  [RISK] top_holder        largest holder owns 10.4% (pools and known exchange/program accounts excluded; RugCheck cannot label every exchange wallet)
  [RISK] top10_holders     top 10 holders own 40.8% (pools and known exchange/program accounts excluded; RugCheck cannot label every exchange wallet)

Jupiter (JUP)  JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN
Summary: 3 risk, 0 warn, 4 ok, 0 not checked   data: RugCheck
  [ ok ] mint_authority    renounced: nobody can create new tokens
  [ ok ] freeze_authority  renounced: nobody can freeze holders' tokens
  [ ok ] transfer_fee      0% fee on every transfer (from RugCheck)
  [ ok ] token_extensions  classic SPL token: no Token-2022 extensions
  [RISK] lp_locked         9.0% of LP-token liquidity is locked or burned ($11,605 of $128,452; those pools are 4% of the $3,362,082 RugCheck sees)
  [RISK] top_holder        largest holder owns 24.8% (pools and known exchange/program accounts excluded; RugCheck cannot label every exchange wallet)
  [RISK] top10_holders     top 10 holders own 64.2% (pools and known exchange/program accounts excluded; RugCheck cannot label every exchange wallet)

Read-only check of public data. Not financial advice. No flags does not mean safe.
```

Read it the right way: these are well-known tokens, and they still get flags. USDC keeps mint and freeze authority on
purpose (it is a regulated stablecoin). Big older tokens often have team, treasury or exchange wallets the API can't
label, and most of their liquidity sits in concentrated-liquidity pools where "LP locked" does not apply. **The tool
reports facts; you decide what they mean for a given token.** For a brand-new memecoin, a live freeze authority, an
unlocked pool or one wallet holding 20% are serious warning signs.

## Levels

| Level | Meaning |
|---|---|
| `ok` | nothing worrying seen for this check |
| `warn` | worth a closer look |
| `risk` | a classic scam or loss sign |
| `n/a` | data not available, which is **not** the same as safe |

Limits are in `token_safety.checks.Limits` and can be changed.

## Limits

- It only reads public data. RugCheck or the RPC can be wrong, late, rate-limited or change format.
- "LP locked %" only covers pools that have LP tokens. Concentrated-liquidity pools (Orca Whirlpools, Meteora DLMM,
  Raydium CLMM) use position NFTs, so the tool says what share of liquidity it could actually measure.
- Holder data can't tell a team vesting wallet or exchange hot wallet from a whale unless RugCheck labels it.
- A token can pass every check and still go to zero. Nothing here predicts price.

## Disclaimer

For education and research only. **Not financial advice.** No profit is promised or implied.

## More free tools

Read-only research tools from the same author. None of them trade, sign or need a wallet.

- [liquidity-volume-check](https://github.com/lovgolf/liquidity-volume-check): 24h volume vs pool liquidity, with a wash-volume warning
- [trading-repo-safety-scanner](https://github.com/lovgolf/trading-repo-safety-scanner): scan a "free trading bot" repo for key-stealing code before you run it
- [backtest-fee-reality-check](https://github.com/lovgolf/backtest-fee-reality-check): see how fees and slippage turn a "winning" backtest into a loser
- [lookahead-bias-checker](https://github.com/lovgolf/lookahead-bias-checker): find backtests that secretly use tomorrow's price
- [awesome-solana-token-safety](https://github.com/lovgolf/awesome-solana-token-safety): free checks to run before buying a Solana token, and their limits
- [solana-copytrade-wallet-grader](https://github.com/lovgolf/solana-copytrade-wallet-grader): grade whether copying a Solana wallet would still pay when you arrive late
- [solana-rugcheck-toolkit](https://github.com/lovgolf/solana-rugcheck-toolkit) · [honest-crypto-backtester](https://github.com/lovgolf/honest-crypto-backtester) · [paper-trading-bot-template](https://github.com/lovgolf/paper-trading-bot-template) · [crypto-trading-research-notes](https://github.com/lovgolf/crypto-trading-research-notes)

## License

MIT, see [LICENSE](LICENSE).
