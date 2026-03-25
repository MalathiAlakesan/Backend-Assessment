import json
import os
from flask import Flask, jsonify, request, abort

app = Flask(__name__)
DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "customers.json")

def load_customers():
   
    with open(DATA_FILE, "r", encoding="utf-8-sig") as f:
        return json.load(f)

CUSTOMERS = load_customers()


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "mock-server"}), 200


@app.route("/api/customers", methods=["GET"])
def get_customers():
    page = request.args.get("page", 1, type=int)
    limit = request.args.get("limit", 10, type=int)

    
    page = max(1, page)
    limit = max(1, min(limit, 100))

    total = len(CUSTOMERS)
    start = (page - 1) * limit
    end = start + limit
    paginated = CUSTOMERS[start:end]

    return jsonify({
        "data": paginated,
        "total": total,
        "page": page,
        "limit": limit
    }), 200


@app.route("/api/customers/<string:customer_id>", methods=["GET"])
def get_customer(customer_id):
    customer = next(
        (c for c in CUSTOMERS if c["customer_id"] == customer_id), None
    )
    if customer is None:
        abort(404)
    return jsonify({"data": customer}), 200


@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Customer not found"}), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
