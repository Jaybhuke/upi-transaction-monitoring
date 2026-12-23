
from flask import Flask, jsonify, request
from datetime import datetime, timezone
from uuid import uuid4
from logging.handlers import RotatingFileHandler
import logging
import os

app = Flask(__name__)

# --------------------------------------------------
# LOGGING CONFIGURATION
# --------------------------------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(BASE_DIR, "logs")

os.makedirs(LOG_DIR, exist_ok=True)

log_file = os.path.join(LOG_DIR, "application.log")

handler = RotatingFileHandler(
    log_file,
    maxBytes=1024 * 1024,
    backupCount=3
)

handler.setFormatter(logging.Formatter(
    "%(asctime)s %(levelname)s %(message)s"
))

app.logger.addHandler(handler)
app.logger.setLevel(logging.INFO)

# --------------------------------------------------
# IN-MEMORY TRANSACTION STORAGE
# --------------------------------------------------

transactions = []

# --------------------------------------------------
# HOME API
# --------------------------------------------------

@app.route("/", methods=["GET"])
def home():
    app.logger.info("Home endpoint accessed")

    return jsonify({
        "application": "UPI Transaction Monitoring Platform",
        "status": "running",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }), 200


# --------------------------------------------------
# HEALTH CHECK API
# --------------------------------------------------

@app.route("/health", methods=["GET"])
def health():

    app.logger.info("Health check requested")

    return jsonify({
        "status": "UP",
        "service": "upi-monitoring-api"
    }), 200


# --------------------------------------------------
# CREATE TRANSACTION API
# --------------------------------------------------

@app.route("/transactions", methods=["POST"])
def create_transaction():

    data = request.get_json(silent=True) or {}

    if "amount" not in data or "status" not in data:
        app.logger.warning("Transaction rejected: Missing required fields")

        return jsonify({
            "error": "amount and status are required"
        }), 400

    try:
        amount = float(data["amount"])

    except (ValueError, TypeError):
        app.logger.warning("Transaction rejected: Invalid amount")

        return jsonify({
            "error": "amount must be numeric"
        }), 400

    if amount <= 0:
        app.logger.warning("Transaction rejected: Amount must be positive")

        return jsonify({
            "error": "amount must be positive"
        }), 400

    status = str(data["status"]).upper()

    if status not in ["SUCCESS", "FAILED", "PENDING"]:
        app.logger.warning("Transaction rejected: Invalid status")

        return jsonify({
            "error": "invalid transaction status"
        }), 400

    transaction = {
        "transaction_id": str(uuid4()),
        "amount": amount,
        "status": status,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

    transactions.append(transaction)

    app.logger.info(
        "Transaction created: ID=%s Amount=%s Status=%s",
        transaction["transaction_id"],
        transaction["amount"],
        transaction["status"]
    )

    return jsonify(transaction), 201


# --------------------------------------------------
# GET ALL TRANSACTIONS API
# --------------------------------------------------

@app.route("/transactions", methods=["GET"])
def get_transactions():

    app.logger.info("All transactions requested")

    return jsonify({
        "total": len(transactions),
        "transactions": transactions
    }), 200


# --------------------------------------------------
# GET TRANSACTION BY ID API
# --------------------------------------------------

@app.route("/transactions/<transaction_id>", methods=["GET"])
def get_transaction(transaction_id):

    for txn in transactions:

        if txn["transaction_id"] == transaction_id:

            app.logger.info(
                "Transaction retrieved: ID=%s",
                transaction_id
            )

            return jsonify(txn), 200

    app.logger.warning(
        "Transaction not found: ID=%s",
        transaction_id
    )

    return jsonify({
        "error": "transaction not found"
    }), 404


# --------------------------------------------------
# APPLICATION METRICS API
# --------------------------------------------------

@app.route("/metrics", methods=["GET"])
def metrics():

    total = len(transactions)

    successful = sum(
        1 for txn in transactions
        if txn["status"] == "SUCCESS"
    )

    failed = sum(
        1 for txn in transactions
        if txn["status"] == "FAILED"
    )

    pending = sum(
        1 for txn in transactions
        if txn["status"] == "PENDING"
    )

    success_rate = (
        round((successful / total) * 100, 2)
        if total > 0 else 0
    )

    app.logger.info("Application metrics requested")

    return jsonify({
        "total_transactions": total,
        "successful_transactions": successful,
        "failed_transactions": failed,
        "pending_transactions": pending,
        "success_rate_percent": success_rate
    }), 200


# --------------------------------------------------
# APPLICATION STARTUP
# --------------------------------------------------

if __name__ == "__main__":

    app.logger.info("UPI Monitoring API starting")

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )

