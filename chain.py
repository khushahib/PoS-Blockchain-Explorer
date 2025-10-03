# chain.py
import json, os, time, hashlib
from wallet import Wallet
from block import Block

CHAIN_FILE = "chain.json"

def load_chain():
    if os.path.exists(CHAIN_FILE):
        with open(CHAIN_FILE,"r") as f:
            return json.load(f)
    return []

def save_chain(chain):
    with open(CHAIN_FILE,"w") as f:
        json.dump(chain, f, indent=2)

def create_genesis():
    w = Wallet()
    genesis = Block(
        index=0,
        prev_hash="0"*64,
        transactions=[],
        validator_pubkey=w.public_key_hex(),
        timestamp=int(time.time())
    )
    genesis.sign(w.sk)
    return genesis, w

def compute_balances(chain_blocks):
    balances = {}
    for b in chain_blocks:
        txs = b.get("transactions", [])
        for tx in txs:
            sender = tx.get("sender")
            recipient = tx.get("recipient")
            amt = tx.get("amount", 0)
            fee = tx.get("fee", 0)
            if sender != "SYSTEM":
                balances[sender] = balances.get(sender, 0) - (amt + fee)
            balances[recipient] = balances.get(recipient, 0) + amt
    return balances

if __name__ == "__main__":
    chain = load_chain()
    if not chain:
        genesis, w = create_genesis()
        chain = [genesis.to_dict(include_signature=True)]
        save_chain(chain)
        print("Genesis created.")
        print("Genesis validator address:", w.address())
        print("Genesis validator pubkey:", w.public_key_hex())
        print("Genesis private key (KEEP SAFE):", w.private_key_hex())
    else:
        print("Chain exists with", len(chain), "blocks.")
