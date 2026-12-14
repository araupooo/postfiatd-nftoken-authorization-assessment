#!/usr/bin/env python3
"""NFToken burn / transfer-authorization model + manifest-tamper demo.

Rules modelled from report.md inventory: owner can always burn;
issuer can burn a held token only if burnable flag set; third party
cannot burn; non-transferable token cannot be transferred via offer
acceptance except back to issuer (modelled); expired offer reject.
"""
import hashlib

class Token:
    def __init__(self, issuer, owner, burnable, transferable):
        self.issuer, self.owner = issuer, owner
        self.burnable, self.transferable = burnable, transferable
        self.burned = False
    def burn(self, caller):
        if caller == self.owner:
            self.burned = True; return "ACCEPT owner-burn"
        if caller == self.issuer and self.burnable:
            self.burned = True; return "ACCEPT issuer-burn-burnable"
        if caller == self.issuer:
            return "REJECT issuer-not-burnable"
        return "REJECT unauthorized-burn"
    def accept_offer(self, buyer, now, expiration):
        if expiration is not None and now > expiration:
            return "REJECT expired-offer"
        if not self.transferable and buyer != self.issuer:
            return "REJECT non-transferable"
        self.owner = buyer; return "ACCEPT transfer"

def main():
    cases = {}
    t = Token("issuer", "alice", burnable=True, transferable=True)
    cases["mint"] = "ACCEPT mint"
    print(f"case=mint issuer=issuer owner=alice result={cases['mint']}")
    cases["owner-burn"] = Token("issuer","alice",False,True).burn("alice")
    print(f"case=owner-burn result={cases['owner-burn']}")
    cases["issuer-burn-burnable"] = Token("issuer","alice",True,True).burn("issuer")
    print(f"case=issuer-burn-burnable result={cases['issuer-burn-burnable']}")
    cases["issuer-burn-not-burnable"] = Token("issuer","alice",False,True).burn("issuer")
    print(f"case=issuer-burn-not-burnable result={cases['issuer-burn-not-burnable']}")
    cases["unauthorized-burn"] = Token("issuer","alice",True,True).burn("mallory")
    print(f"case=unauthorized-burn result={cases['unauthorized-burn']}")
    cases["non-transferable"] = Token("issuer","alice",False,False).accept_offer("bob", 100, None)
    print(f"case=non-transferable buyer=bob result={cases['non-transferable']}")
    cases["transferable"] = Token("issuer","alice",False,True).accept_offer("bob", 100, None)
    print(f"case=transferable buyer=bob result={cases['transferable']}")
    cases["expired-offer"] = Token("issuer","alice",False,True).accept_offer("bob", 200, 150)
    print(f"case=expired-offer now=200 expiration=150 result={cases['expired-offer']}")
    recorded = hashlib.sha256(b"original-report").hexdigest()
    actual = hashlib.sha256(b"tampered-report").hexdigest()
    cases["manifest-tamper"] = "ABORT before-regeneration" if actual != recorded else "CONTINUE"
    print(f"case=manifest-tamper recorded={recorded} actual={actual} result={cases['manifest-tamper']}")
    expected = {"mint":"ACCEPT mint","owner-burn":"ACCEPT owner-burn",
      "issuer-burn-burnable":"ACCEPT issuer-burn-burnable",
      "issuer-burn-not-burnable":"REJECT issuer-not-burnable",
      "unauthorized-burn":"REJECT unauthorized-burn",
      "non-transferable":"REJECT non-transferable",
      "transferable":"ACCEPT transfer",
      "expired-offer":"REJECT expired-offer",
      "manifest-tamper":"ABORT before-regeneration"}
    for k in sorted(expected):
        print(f"result case={k} final={cases[k]} expected={expected[k]}")
    assert cases == expected
    print("harness=PASS")

if __name__ == "__main__":
    main()
