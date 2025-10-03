import json, os, time, hashlib

# ----------------------------
# Block Class
# ----------------------------
class Block:
    def __init__(self, index, prev_hash, transactions, validator, timestamp=None, signature=""):
        self.index = index
        self.prev_hash = prev_hash
        self.transactions = transactions # list of dicts
        self.validator = validator
        self.timestamp = timestamp or int(time.time())
        self.signature = signature

    def to_dict(self):
        return {
            "index": self.index,
            "prev_hash": self.prev_hash,
            "transactions": self.transactions,
            "validator": self.validator,
            "timestamp": self.timestamp,
            "signature": self.signature
        }

# ----------------------------
# Persistence Helpers
# ----------------------------
def load_chain(filename="chain.json"):
    if os.path.exists(filename):
        with open(filename, "r") as f:
            return json.load(f)
    return []

def save_chain(chain, filename="chain.json"):
    with open(filename, "w") as f:
        json.dump(chain, f, indent=4)

def get_last_block(chain):
    if len(chain) > 0:
        return chain[-1]
    return None

# ----------------------------
# Hash Helper
# ----------------------------
def calculate_hash(block_dict):
    block_string = json.dumps(block_dict, sort_keys=True).encode()
    return hashlib.sha256(block_string).hexdigest()
