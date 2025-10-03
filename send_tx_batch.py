# send_tx_batch.py
import json
from transaction import Transaction
from transaction_pool import add_transaction
from wallet import Wallet

def load_wallets(fn="wallets.json"):
    return json.load(open(fn))

def make_tx(from_priv, to_address, amount):
    w = Wallet(from_priv)
    tx = Transaction(sender=w.address(), recipient=to_address, amount=amount, fee=0, nonce=0)
    tx.sign(w.sk)
    ok, msg = add_transaction(tx.to_dict(include_sig=True))
    return ok, msg

if __name__ == "__main__":
    wallets = load_wallets()
    sender = wallets[0]
    recipient = wallets[1]["address"]

    # create 5 txs of incremental amounts
    for i in range(1,6):
        ok,msg = make_tx(sender["priv"], recipient, amount=i)
        print("tx", i, ok, msg)
