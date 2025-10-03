# transaction.py
import json, hashlib
from ecdsa import VerifyingKey, SECP256k1

class Transaction:
    def __init__(self, sender, recipient, amount, fee=0, nonce=0, signature=None, pubkey=None):
        self.sender = sender
        self.recipient = recipient
        self.amount = amount
        self.fee = fee
        self.nonce = nonce
        self.signature = signature
        self.pubkey = pubkey

    def to_dict(self, include_sig=False):
        d = {
            "sender": self.sender,
            "recipient": self.recipient,
            "amount": self.amount,
            "fee": self.fee,
            "nonce": self.nonce
        }
        if include_sig:
            d["signature"] = self.signature
            d["pubkey"] = self.pubkey
        return d

    def hash(self):
        return hashlib.sha256(json.dumps(self.to_dict(), sort_keys=True).encode()).hexdigest()

    def sign(self, signing_key):
        # signing_key = ecdsa.SigningKey
        self.signature = signing_key.sign(self.hash().encode()).hex()
        self.pubkey = signing_key.get_verifying_key().to_string().hex()

    def verify(self):
        if not self.signature or not self.pubkey:
            return False
        try:
            vk = VerifyingKey.from_string(bytes.fromhex(self.pubkey), curve=SECP256k1)
            return vk.verify(bytes.fromhex(self.signature), self.hash().encode())
        except Exception:
            return False
