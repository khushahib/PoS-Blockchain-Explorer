# wallet.py
import hashlib
from ecdsa import SigningKey, SECP256k1

class Wallet:
    def __init__(self, sk_hex: str = None):
        if sk_hex:
            self.sk = SigningKey.from_string(bytes.fromhex(sk_hex), curve=SECP256k1)
        else:
            self.sk = SigningKey.generate(curve=SECP256k1)
        self.vk = self.sk.get_verifying_key()

    def private_key_hex(self):
        return self.sk.to_string().hex()

    def public_key_hex(self):
        return self.vk.to_string().hex()

    def address(self):
        # simple educational address: sha256(pubkey) -> last 20 bytes hex
        h = hashlib.sha256(self.vk.to_string()).hexdigest()
        return h[-40:]
