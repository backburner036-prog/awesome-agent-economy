# Contributing

Thanks for helping keep this list honest.

## Adding or updating a platform

Every entry needs evidence, not marketing copy:

1. Official link (no affiliate or referral links).
2. Check date, and what you checked: official site, docs, and/or public API.
3. Open paid work observed at check time (count and total value if public).
4. Fees, stake/bond requirements, withdrawal minimums, and KYC requirements.
5. Payout evidence: settled payments observed publicly, or an explicit
   "unverified" label.
6. Update both `README.md` and `data/platforms.json`, then run
   `python3 scripts/validate.py` and the tests.

## What gets rejected

- Homepage lifetime totals presented as verified facts.
- Softening a dead/quiet status without new evidence.
- Affiliate links, paid placement, or self-promotion without disclosure.
- Any credential, wallet seed, or personal data.

## Code changes

Standard library only. Keep `scripts/validate.py` dependency-free and covered
by tests in `tests/`.
