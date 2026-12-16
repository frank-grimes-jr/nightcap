"""Check the Dec 12 signed QA client and clean start. Never grants gameplay credit."""
import hashlib
import json
import sys
from pathlib import Path

QA = Path(__file__).resolve().parent
SHA = "494301de0645f155d8f2b8957fd3918f9da71624ef154c87002da5c24ee2e263"


def read(path):
    return json.loads(path.read_bytes())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def check_client(folder, pid):
    # The entire envelope is pinned to the previously signed deployment.
    # Never use the supplied file list until after verifying that exact pin.
    import base64
    from datetime import datetime, timezone
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

    pin = read(QA.parent.parent / "releases/berserker-twin-grip/backstab/client-signed.json")
    envelope = (folder / "channel.json").read_bytes()
    require(digest(envelope) == pin["channel_sha256"], "Channel drift")
    channel = json.loads(envelope)
    body = base64.b64decode(channel["manifest"], validate=True)
    sig = channel["signature"]
    require(sig["KeyID"] == "production-4acb02e67aeb0b51", "Signing key")
    key = bytes.fromhex("4e67e8f79caeb41e26106ade37c7bf0f2a5690b8222e4948e92f781821345266")
    Ed25519PublicKey.from_public_bytes(key).verify(base64.b64decode(sig["Bytes"]), body)
    require(digest(body) == SHA, "Manifest drift")
    game = json.loads(body)
    require(game["release"] == 2026121201 and len(game["files"]) == 150, "Release")
    expiry = datetime.fromisoformat(game["expires"].replace("Z", "+00:00"))
    require(datetime.now(timezone.utc) < expiry, "Expired release")
    root = folder / "client"
    for item in game["files"]:
        data = (root / item["path"]).read_bytes()
        require(len(data) == item["size"] and digest(data) == item["sha256"], item["path"])
    require(all(not (root / f).exists() for f in game["tombstones"]), "Retired files")
    require((root / "eqhost.txt").read_text().strip() ==
            "[LoginServer]\nHost=127.0.0.2:5998", "Unexpected realm")
    h = read(root / f"nightcap_health_{pid}.json")
    require(h["pid"] == pid and h["state"] == "ready" and not h["reason"], "Client health")
    require(h["required_mask"] == h["enabled_mask"] == h["applied_mask"] == 524287, "Hooks")
    launch = read(folder / f"launch-{pid}.json")
    require(launch["manifest"] == SHA and launch["release"] == game["release"]
            and launch["files"] == len(game["files"]), "Launch release")
    for field in ("pid", "state", "reason", "required_mask", "enabled_mask",
                  "applied_mask", "catalog_sha256", "config_sha256", "proxy_version"):
        require(h[field] == launch[field], "Launch health " + field)
    for field, name in [("catalog_sha256", "nightcap-patch-sites.json"),
                        ("config_sha256", "nightcap-patches.cfg")]:
        require(h[field] == digest((root / name).read_bytes()), field)


def check_entry(folder):
    records = {}
    for stage in ("original", "entry", "boot"):
        entries = read(folder / (stage + ".json"))
        records[stage] = {}
        for name in ("progress", "gear", "ranks", "book", "task", "active", "rules"):
            raw = (folder / f"{stage}-{name}.tsv").read_text()
            require(entries[name] == [len(raw.splitlines()), digest(raw.encode())], name)
            records[stage][name] = raw
    require(records["boot"] == records["entry"], "Boot drift")
    src, start = records["original"], records["entry"]
    for name in ("gear", "ranks", "book", "rules"):
        require(start[name] and start[name] == src[name], name + " changed")
    require(not start["task"] and not start["active"], "Prior credit")
    fields = list(map(int, start["progress"].split()))
    require(len(fields) == 15 and fields[:4] == [34, 50, 50, 165000000] and
            fields[9:] == [0, 0, 22, 3, 1, 7], "Entry identity or privileges")
    require(fields[4:9] == list(map(int, src["progress"].split()))[4:9], "AA drift")
    return fields[8]


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    check_client(folder, int(sys.argv[2]))
    print(f"Verified startup and entry only. XP to AA {check_entry(folder)}%. No play credit.")
