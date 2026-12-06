# Local correction preparation

This operator prepares an isolated candidate only. It does not install SQL,
select an image, stop/start LocalDev, change admission, or expose activation.
Production is rejected.

`package_local.py --spec <reviewed-spec.json> --destination <fresh-stage>` runs
offline. The spec binds the retained LocalDev v3 helper manifest, current public
capture, correction plan/projection and generated forward/inverse SQL, typed
layout provenance, exact before/after Dungeon and Lantern catalogs, candidate
zone and native validator, and build receipt. All payload files receive SHA-256
pins. The previous 24-field rounding policy is retained only as field/layout
metadata; correction values come from explicit reviewed before/after vectors.

Create the exact archive directory named by the reviewed spec before preparation.
It must be an existing absolute directory, not a symlink. The storage gate refuses
an absent directory before writing the preparation-started marker or building a
candidate image. That precondition refusal does not permit changing the package.

After package review, invoke the *packaged* helper:

```
python <fresh-stage>/prepare_local.py --stage <fresh-stage> --manifest-sha256 <reviewed-sha256>
```

Preparation authenticates every payload before imports, refuses bytecode and
replay, takes the retained deployment locks, checks disk capacity, and records
the current live baseline. It builds an isolated image and public-content clone,
tests forward/replay/inverse/forward, verifies all item full-row hashes and the
outside fingerprint, checks 51 schema/671 content predicates plus Lantern,
rebuilds the native item cache, compares every byte except explicit deltas, and
runs both compiled item guard catalogs. Live AA, runtime generation, workers,
configuration, public client files, other services and item rows must remain
unchanged. A failure preserves evidence and never writes a prepared receipt.

Live installation requires a separately reviewed operator after this rehearsal
passes. It must retain zero-player admission checks, a verified backup, saved
spawn/corpse state, market offers, AA hashes and client publication preservation,
locked startup with matching cache and zone, and open-state verification. The
old v3 activation command is not a supported shortcut for this correction.
