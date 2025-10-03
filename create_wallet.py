# create_wallets.py
import json
from wallet import Wallet

def create(n=3, out="wallets.json"):
    wallets = []
    for i in range(n):
        w = Wallet()
        wallets.append({
            "address": w.address(),
            "priv": w.private_key_hex(),
            "pub": w.public_key_hex()
        })
    with open(out, "w") as f:
        json.dump(wallets, f, indent=2)
    print(f"Created {n} wallets -> {out}")
    for i,w in enumerate(wallets):
        print(i, w["address"], "priv(first12):", w["priv"][:12]+"...", "pub(first12):", w["pub"][:12]+"...")

if __name__ == "__main__":
    import sys
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    create(n)
