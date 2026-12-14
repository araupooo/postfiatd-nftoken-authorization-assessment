# Postfiatd NFToken burn and transfer-authorization assessment (gap-closed)

Pinned postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
[source]/[modelled] labels. Extends prior NFToken mint/offer
coverage with issuer-versus-holder burn and transfer authorization.

## Gap audit

| Coverage | Prior | This revision |
|---|---|---|
| Mint/offer basics | covered | case=mint, case=transferable |
| Owner burn | missing | case=owner-burn |
| Issuer burn burnable / not | missing | case=issuer-burn-burnable, case=issuer-burn-not-burnable |
| Unauthorized burn | missing | case=unauthorized-burn |
| Non-transferable transfer | missing | case=non-transferable |
| Expired offer | partial | case=expired-offer |
| Manifest tamper abort | missing | case=manifest-tamper + CI order |

## Inventory [source]

| Element | Evidence |
|---|---|
| Owner always burn; issuer only if burnable | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/NFTokenBurn.cpp#L48-L49 |
| Non-owner burn path checks issuer identity | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/NFTokenBurn.cpp#L50-L58 |
| Burn blocked with too many offers (metadata bound) | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/NFTokenBurn.cpp#L69-L70 |
| BurnedNFTokens counter incremented | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/NFTokenBurn.cpp#L91-L96 |
| Offer expiration checked on accept | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/NFTokenAcceptOffer.cpp#L75 |

## Findings

1. **MEDIUM** [source] Burnable flag gives issuer permanent
   destruction power over holder assets; holders must check the
   flag before acquiring (NFTokenBurn.cpp#L48-L49).
2. **LOW** [source] Burn with many offers is blocked, so offer
   spam can grief an owner's burn (NFTokenBurn.cpp#L69-L70).
3. **LOW** [modelled] Non-transferable enforcement depends on
   offer-acceptance path checks; direct transfer paths must be
   audited per amendment.

Remediation: surface burnable/transferable flags in wallets,
monitor issuer burns of held tokens, expire stale offers.

Claim index: inventory→permalinks, gap audit→table, cases→
evidence/harness.log, digests→evidence/SHA256SUMS verified in CI
before regeneration, tamper→manifest-tamper log line + ci.yml.
