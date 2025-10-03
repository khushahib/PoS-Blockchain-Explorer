# transaction_pool.py
import json, os
from transaction import Transaction

MEMPOOL_FILE = "mempool.json"

def load_mempool():
    if os.path.exists(MEMPOOL_FILE):
        with open(MEMPOOL_FILE, "r") as f:
            return json.load(f)
    return []

def save_mempool(mempool):
    with open(MEMPOOL_FILE, "w") as f:
        json.dump(mempool, f, indent=2)

def add_transaction(tx_dict):
    """
    tx_dict = Transaction.to_dict(include_sig=True)
    verifies signature before adding.
    """
    tx = Transaction(
        sender=tx_dict["sender"],
        recipient=tx_dict["recipient"],
        amount=tx_dict["amount"],
        fee=tx_dict.get("fee", 0),
        nonce=tx_dict.get("nonce", 0),
        signature=tx_dict.get("signature"),
        pubkey=tx_dict.get("pubkey")
    )
    if not tx.verify():
        return False, "Invalid signature"
    mempool = load_mempool()
    mempool.append(tx.to_dict(include_sig=True))
    save_mempool(mempool)
    return True, "Transaction added to mempool"

def pop_transactions(limit=None):
    mempool = load_mempool()
    if not mempool:
        return []
    if limit is None:
        selected = mempool
        mempool = []
    else:
        selected = mempool[:limit]
        mempool = mempool[limit:]
    save_mempool(mempool)
    return selected

if __name__ == "__main__":
    print("Mempool size:", len(load_mempool()))
