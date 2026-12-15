#!/usr/bin/env python3
"""license.py — HWID-locked license (ek key = ek PC). Simple offline stub.

    python3 tools/license.py hwid               # is PC ka Hardware ID
    python3 tools/license.py activate BX-....    # key + hwid save -> license.lic
    python3 tools/license.py check               # valid hai ya nahi

NOTE: Ye simple local gate hai. Bechne ke liye isko apne key-server (jaise
bodycam-studio ka Cloudflare Worker) se wire kar sakte ho. License code
edit/bypass nahi hota.
"""
import hashlib, json, os, platform, sys, uuid

ROOT = os.path.dirname(os.path.abspath(os.path.dirname(__file__)))
LIC = os.path.join(ROOT, "license.lic")


def hwid():
    raw = f"{platform.node()}|{platform.machine()}|{uuid.getnode()}"
    return "-".join(hashlib.sha256(raw.encode()).hexdigest()[:16].upper()[i:i + 4] for i in range(0, 16, 4))


def activate(key):
    data = {"key": key, "hwid": hwid()}
    with open(LIC, "w") as f:
        json.dump(data, f)
    print(f"✅ Activated on {data['hwid']}  (key {key})")


def check(verbose=True):
    if not os.path.exists(LIC):
        if verbose:
            print(f"❌ License nahi. HWID: {hwid()}  → `python3 tools/license.py activate <KEY>`")
        return False
    d = json.load(open(LIC))
    ok = d.get("hwid") == hwid()
    if verbose:
        print("✅ License valid." if ok else f"❌ License doosre PC ka. Is PC ka HWID: {hwid()}")
    return ok


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "hwid":
        print(hwid())
    elif cmd == "activate":
        activate(sys.argv[2])
    else:
        sys.exit(0 if check() else 1)
