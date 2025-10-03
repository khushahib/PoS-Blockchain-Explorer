# node.py (FINAL PoS-ready)
import json, os, time, hashlib, sys, random
from flask import Flask, jsonify, request, send_from_directory

app = Flask(__name__, static_folder=".")

CHAIN_FILE = "chain.json"
STAKE_FILE = "stake_registry.json"
MEMPOOL_FILE = "mempool.json"

BLOCK_TX_LIMIT = 50
REWARD = 10 # validator reward per forged block

# ---------------- Helpers ----------------
def load_json(file, default):
    if os.path.exists(file):
        try:
            with open(file, "r") as f:
                return json.load(f)
        except Exception:
            return default
    return default

def save_json(file, data):
    with open(file, "w") as f:
        json.dump(data, f, indent=2)

def ensure_files():
    if not os.path.exists(CHAIN_FILE):
        genesis = [{
            "index": 0,
            "prev_hash": "0",
            "timestamp": time.time(),
            "transactions": [],
            "validator": "SYSTEM",
            "signature": "unsigned-genesis"
        }]
        save_json(CHAIN_FILE, genesis)
    if not os.path.exists(MEMPOOL_FILE):
        save_json(MEMPOOL_FILE, [])
    if not os.path.exists(STAKE_FILE):
        save_json(STAKE_FILE, {})

def load_chain():
    c = load_json(CHAIN_FILE, [])
    return c if isinstance(c, list) else []

def save_chain(chain):
    save_json(CHAIN_FILE, chain)

def load_mempool():
    m = load_json(MEMPOOL_FILE, [])
    return m if isinstance(m, list) else []

def save_mempool(m):
    save_json(MEMPOOL_FILE, m)

def load_stakes():
    s = load_json(STAKE_FILE, {})
    if isinstance(s, list):
        return {}
    if not isinstance(s, dict):
        return {}
    return s

def save_stakes(stakes):
    save_json(STAKE_FILE, stakes)

def block_hash(block):
    b = dict(block)
    b.pop("signature", None)
    return hashlib.sha256(json.dumps(b, sort_keys=True).encode()).hexdigest()

def check_chain_integrity(chain):
    for i, blk in enumerate(chain):
        if i == 0:
            continue
        prev = chain[i-1]
        if blk.get("prev_hash") != block_hash(prev):
            return False, f"prev_hash mismatch at block {i}"
    return True, "ok"

# PoS validator selection: weighted random by stake
def choose_validator():
    stakes = load_stakes()
    if not stakes:
        return None
    addrs = []
    weights = []
    for addr, info in stakes.items():
        w = 0
        try:
            w = float(info.get("stake", 0))
        except:
            w = 0
        addrs.append(addr)
        weights.append(max(0.0, w))
    if len(addrs) == 0:
        return None
    if sum(weights) == 0:
        return random.choice(addrs)
    return random.choices(addrs, weights=weights, k=1)[0]

# Compute balances from chain + subtract mempool reservations
def calculate_balances():
    chain = load_chain()
    mempool = load_mempool()
    balances = {}
    # apply chain txs
    for block in chain:
        for tx in block.get("transactions", []):
            sender = tx.get("sender") or tx.get("from")
            receiver = tx.get("recipient") or tx.get("to")
            amt = tx.get("amount", 0)
            if sender and sender != "SYSTEM":
                balances[sender] = balances.get(sender, 0) - amt
            if receiver:
                balances[receiver] = balances.get(receiver, 0) + amt
    # apply mempool reservations (subtract pending sends)
    for tx in mempool:
        sender = tx.get("sender") or tx.get("from")
        amt = tx.get("amount", 0)
        if sender and sender != "SYSTEM":
            balances[sender] = balances.get(sender, 0) - amt
    return balances

# ---------------- Frontend serve ----------------
@app.route("/")
def serve_frontend():
    return send_from_directory(os.getcwd(), "explorer.html")

# ---------------- API routes ----------------
@app.route("/blocks", methods=["GET"])
def api_blocks():
    return jsonify(load_chain())

@app.route("/block/<int:index>", methods=["GET"])
def api_block(index):
    chain = load_chain()
    if 0 <= index < len(chain):
        return jsonify(chain[index])
    return jsonify({"error": "block not found"}), 404

@app.route("/mempool", methods=["GET"])
def api_mempool():
    return jsonify(load_mempool())

@app.route("/balances", methods=["GET"])
def api_balances():
    return jsonify(calculate_balances())

@app.route("/balance/<address>", methods=["GET"])
def api_balance(address):
    bals = calculate_balances()
    return jsonify({address: bals.get(address, 0)})

@app.route("/stakes", methods=["GET"])
def api_stakes():
    return jsonify(load_stakes())

# create a normal transaction -> adds to mempool
@app.route("/tx", methods=["POST"])
def api_tx():
    body = request.get_json() or {}
    sender = body.get("sender")
    recipient = body.get("recipient")
    try:
        amount = float(body.get("amount", 0))
    except:
        return jsonify({"error": "amount must be numeric"}), 400
    if not sender or not recipient or amount <= 0:
        return jsonify({"error": "sender, recipient and positive amount required"}), 400

    # check available balance (chain+mempool accounted)
    balances = calculate_balances()
    avail = balances.get(sender, 0)
    if avail < amount:
        return jsonify({"error": "insufficient funds (including mempool reservations)", "available": avail}), 400

    tx = {"sender": sender, "recipient": recipient, "amount": amount}
    mempool = load_mempool()
    mempool.append(tx)
    save_mempool(mempool)
    return jsonify({"status": "tx added", "tx": tx}), 201

# stake endpoint - registers stake and creates mempool reservation
@app.route("/stake", methods=["POST"])
def api_stake():
    body = request.get_json() or {}
    address = body.get("address")
    try:
        amount = float(body.get("amount", 0))
    except:
        return jsonify({"error": "amount must be numeric"}), 400
    pub = body.get("pubkey")
    if amount <= 0:
        return jsonify({"error": "invalid amount"}), 400
    if not address:
        return jsonify({"error": "address required"}), 400

    # check available balance
    balances = calculate_balances()
    avail = balances.get(address, 0)
    if avail < amount:
        return jsonify({"error": "insufficient available balance to stake", "available": avail}), 400

    stakes = load_stakes()
    info = stakes.get(address, {"stake": 0})
    info["stake"] = float(info.get("stake", 0)) + amount
    if pub:
        info["pubkey"] = pub
    stakes[address] = info
    save_stakes(stakes)

    # reservation tx in mempool (so available balance reduces immediately)
    mempool = load_mempool()
    tx = {"sender": address, "recipient": "STAKE", "amount": amount}
    mempool.append(tx)
    save_mempool(mempool)

    return jsonify({"status": "stake added", "stake": stakes[address], "tx": tx}), 201

# forge / produce a block using PoS selection
@app.route("/forge", methods=["POST"])
def api_forge():
    body = request.get_json() or {}
    # allow test-specified validator
    validator = body.get("validator")
    chain = load_chain()
    mempool = load_mempool()

    if not validator:
        validator = choose_validator() or "API-NODE"

    # create reward tx
    reward_tx = {"sender": "SYSTEM", "recipient": validator, "amount": REWARD, "fee": 0, "nonce": 0}

    # include up to BLOCK_TX_LIMIT from mempool
    txs_included = mempool[:BLOCK_TX_LIMIT]
    new_block = {
        "index": len(chain),
        "prev_hash": block_hash(chain[-1]) if chain else "0"*64,
        "timestamp": time.time(),
        "transactions": [reward_tx] + txs_included,
        "validator": validator,
        "signature": "unsigned-node"
    }

    # append & verify
    chain.append(new_block)
    ok, msg = check_chain_integrity(chain)
    if not ok:
        chain.pop()
        return jsonify({"error": "integrity_failed", "message": msg}), 500

    save_chain(chain)
    # remove included txs from mempool
    remaining = mempool[len(txs_included):]
    save_mempool(remaining)
    return jsonify(new_block), 201

# ---------------- Run ----------------
if __name__ == "__main__":
    ensure_files()
    port = 5000
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except:
            pass
    print(f"Starting node on http://127.0.0.1:{port} (open / for explorer)")
    app.run(host="127.0.0.1", port=port, debug=True)
