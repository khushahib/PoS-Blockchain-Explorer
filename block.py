import hashlib, json, time
from ecdsa import SigningKey, VerifyingKey, SECP256k1, BadSignatureError

class Block:
    def __init__(self, index, prev_hash, transactions, validator_pubkey, timestamp=None, signature=None):
        self.index = index
        self.prev_hash = prev_hash
        self.transactions = transactions
        self.validator = validator_pubkey
        self.timestamp = timestamp or int(time.time())
        self.signature = signature

    def compute_hash(self):
        """Calculate block hash (without signature)."""
        block_string = json.dumps({
            "index": self.index,
            "prev_hash": self.prev_hash,
            "transactions": self.transactions,
            "validator": self.validator,
            "timestamp": self.timestamp
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()

    def sign(self, privkey: SigningKey):
        """Sign the block using validator's private key."""
        msg = self.compute_hash().encode()
        self.signature = privkey.sign(msg).hex()

    def verify_signature(self):
        """Verify block signature using validator pubkey."""
        try:
            vk = VerifyingKey.from_string(bytes.fromhex(self.validator), curve=SECP256k1)
            return vk.verify(bytes.fromhex(self.signature), self.compute_hash().encode())
        except BadSignatureError:
            return False
        except Exception:
            return False

    def to_dict(self, include_signature=True):
        data = {
            "index": self.index,
            "prev_hash": self.prev_hash,
            "transactions": self.transactions,
            "validator": self.validator,
            "timestamp": self.timestamp
        }
        if include_signature:
            data["signature"] = self.signature
        return data

    @staticmethod
    def from_dict(data):
        return Block(
            index=data["index"],
            prev_hash=data["prev_hash"],
            transactions=data["transactions"],
            validator_pubkey=data["validator"],
            timestamp=data.get("timestamp"),
            signature=data.get("signature")
        )






# // python stake_cli.py "2323b1aee540665a347bd9012c58880fdcb38fc641463e3fbe5818cda69396b2" 200

# // python stake_cli.py "d696796269611dc7966b6d5cf963dcc997318bd7400f4d90688d0826e7266412" 200


# PS D:\mini-pos> python chain.py
# Genesis created.
# Genesis validator address: 3c13a104420eee5cb0de1afb274c8bca6a2a3cb3
# Genesis validator pubkey: c9376b70e227d9b8151ce820d781e1e30fd33c768e93ad25a5bfac7829dcdf4cf28f3974162ccec1da815322d7e02b06ba83985d3fdd1b0c2d0ae31b05b2b2c0
# Genesis private key (KEEP SAFE): 527d86eabc88c302e6ddb7bc85371ad4d81e90b2f6a354ffc31de331c036cca9




# PS D:\mini-pos> python make_tx_demo.py
# Sender address: 58dfb72107bcf4b0675d4fbb245bb292bb23ea24
# Sender privkey (KEEP SAFE to sign blocks): 807dcbe3d31622854ffdd8c405f40485d3f2ab63aeb0e93dc35f8d066c056131
# Recipient address: c6d0c18b9a37655f7b44b329a5c9b358701928f1
# True Transaction added to mempool




# PS D:\mini-pos> python explorer.py mempool
# Mempool:
# [{'sender': '58dfb72107bcf4b0675d4fbb245bb292bb23ea24', 'recipient': 'c6d0c18b9a37655f7b44b329a5c9b358701928f1', 'amount':
#  5, 'fee': 0, 'nonce': 0, 'signature': '214b1d9b2ade9613b06e7a25275d3df1fe8ebc888021de68d1d74136488242b63952d3a53a106101f200f004805c2b88f711439f4d1909590a78cfa551a29a48',
#   'pubkey': 'cac16838710b3880ff535227dfa4879ab56e0f79dac6fa7641b81bf861d4ca5c0108b713f4b33d7afc591712941292f2fadf3d266608d9829f6f2999457cda73'}]




# PS D:\mini-pos> python stake_demo.py
# new stake: {'address': '3c13a104420eee5cb0de1afb274c8bca6a2a3cb3', 
# 'stake': 100, 'pubkey': 'c9376b70e227d9b8151ce820d781e1e30fd33c768e93ad25a5bfac7829dcdf4cf28f3974162ccec1da815322d7e02b06ba83985d3fdd1b0c2d0ae31b05b2b2c0'}




# PS D:\mini-pos> python miner.py
# True Block 1 produced by validator c9376b70e227d9b8...




# PS D:\mini-pos> python make_tx_demo.py
# Sender address: a7a96d9ef369b5fc71082be1718e5503ce154e5d
# Sender privkey (KEEP SAFE to sign blocks): f76b4a0437a659bad345a8bcc88b9789d0b22cc28591088ece2d9fb84b9ba09b
# Recipient address: 0f81a43cd6711c9f852e711c5fab97303c43eea5
# True Transaction added to mempool




# PS D:\mini-pos> python create_wallet.py 3
# Created 3 wallets -> wallets.json
# 0 154320096fe953e436d828269b02df5a32d912b9 priv(first12): d69679626961... pub(first12): 5a28255e4bd8...
# 1 18578571e52f37abb422550c6fc2f70ec3a91af5 priv(first12): 7c01de45f718... pub(first12): d2250421881b...
# 2 72b816b67dd56e46396acebd5bf9f9f9e576d9cd priv(first12): 2323b1aee540... pub(first12): d2ebf1ec6561...



# PS D:\mini-pos> python stake_cli.py "2323b1aee540665a347bd9012c58880fdcb38fc641463e3fbe5818cda69396b2" 200
# staked: {'address': '72b816b67dd56e46396acebd5bf9f9f9e576d9cd', 'stake': 200, 'pubkey': 'd2ebf1ec65618a79cb65ae69399667f95501d37dbc61eb5fb047d879ffe5535e2a4ab12c010c1bb8330533b110316576c35021681bac4762e66b719e75f22469'}




# PS D:\mini-pos> python stake_cli.py "d696796269611dc7966b6d5cf963dcc997318bd7400f4d90688d0826e7266412" 200
# staked: {'address': '154320096fe953e436d828269b02df5a32d912b9', 'stake': 200, 'pubkey': '5a28255e4bd85f9d9adad249ac25ad4cfe9b326eb534d0fc6779a3e9924af3791c0f858ff3ede64ab24881dc1b8e3f7007261fc0055a9cdf2722b0764eef724b'}




# PS D:\mini-pos> python send_tx_batch.py 
# tx 1 True Transaction added to mempool
# tx 2 True Transaction added to mempool
# tx 3 True Transaction added to mempool
# tx 4 True Transaction added to mempool
# tx 5 True Transaction added to mempool




# PS D:\mini-pos> python miner.py
# True Block 2 produced by validator 5a28255e4bd85f9d...



# PS D:\mini-pos> python miner.py
# True ✅ Block 8 produced by validator 5a28255e4bd85f9d...