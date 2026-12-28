import json
import os
import random
from datetime import datetime, timedelta
import pandas as pd

OUTPUT_DIR = os.path.join("data_pipeline", "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

NUM_CUSTOMERS = 25
NUM_TRANSACTIONS = 500

FIRST_NAMES = [
    "Arjun", "Priya", "Vikram", "Sneha", "Rahul", "Ananya", "Karthik",
    "Divya", "Rohan", "Meera", "Suresh", "Kavya", "Aditya", "Neha", "Siddharth",
]
LAST_NAMES = [
    "Reddy", "Nair", "Mehta", "Rao", "Sharma", "Verma", "Patel",
    "Iyer", "Gupta", "Joshi", "Kulkarni", "Menon", "Das", "Singh",
]
CHANNELS = ["UPI", "NEFT_RTGS", "MOBILE_BANKING", "CREDIT_CARD", "ATM"]
CHANNEL_WEIGHTS = [0.45, 0.15, 0.18, 0.14, 0.08]
STATUSES = ["SUCCESS", "FAILED", "PENDING"]
STATUS_WEIGHTS = [0.85, 0.08, 0.07]
SOURCES = ["MYSQL", "ORACLE", "REST_API"]


def generate_customers_and_accounts(n: int):
    customers = []
    accounts = []
    for i in range(1, n + 1):
        cust_id = f"CUST-{1000 + i}"
        acct_id = f"ACC-{100000 + i * 37}"
        full_name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        acct_type = random.choice(["SAVINGS", "CURRENT"])
        status = random.choices(["ACTIVE", "INACTIVE"], weights=[0.9, 0.1])[0]

        customers.append({
            "customer_id": cust_id,
            "customer_name": full_name,
            "account_type": acct_type,
            "account_status": status,
        })
        accounts.append({
            "account_id": acct_id,
            "customer_id": cust_id,
            "account_type": acct_type,
            "currency": "INR",
            "status": status,
            "created_at": (datetime(2025, 1, 1) + timedelta(days=random.randint(0, 300))).strftime("%Y-%m-%d"),
        })
    return customers, accounts


def generate_transactions(accounts: list[dict], n: int):
    now = datetime(2026, 12, 28, 12, 0, 0)
    rows = []
    for i in range(1, n + 1):
        acct = random.choice(accounts)
        channel = random.choices(CHANNELS, weights=CHANNEL_WEIGHTS)[0]
        status = random.choices(STATUSES, weights=STATUS_WEIGHTS)[0]
        txn_type = random.choices(["DEBIT", "CREDIT"], weights=[0.65, 0.35])[0]

        # Occasional high-value outliers for fraud rules
        if random.random() < 0.04:
            amount = round(random.uniform(150000, 550000), 2)
        elif channel == "NEFT_RTGS":
            amount = round(random.uniform(25000, 140000), 2)
        elif channel == "UPI":
            amount = round(random.uniform(100, 15000), 2)
        else:
            amount = round(random.uniform(500, 45000), 2)

        txn_dt = now - timedelta(
            days=random.randint(0, 14),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59),
        )
        rows.append({
            "transaction_id": f"TXN-{20000 + i}",
            "customer_id": acct["customer_id"],
            "account_id": acct["account_id"],
            "transaction_date": txn_dt.strftime("%Y-%m-%d %H:%M:%S"),
            "transaction_type": txn_type,
            "payment_channel": channel,
            "transaction_amount": amount,
            "currency": "INR",
            "transaction_status": status,
            "source_system": random.choice(SOURCES),
        })
    return rows


def main():
    random.seed(42)
    customers, accounts = generate_customers_and_accounts(NUM_CUSTOMERS)
    transactions = generate_transactions(accounts, NUM_TRANSACTIONS)

    # Save CSV, JSON, and Parquet
    cust_path = os.path.join(OUTPUT_DIR, "customers.csv")
    acct_path = os.path.join(OUTPUT_DIR, "accounts.json")
    txn_csv_path = os.path.join(OUTPUT_DIR, "transactions.csv")
    txn_parquet_path = os.path.join(OUTPUT_DIR, "transactions.parquet")

    pd.DataFrame(customers).to_csv(cust_path, index=False)
    with open(acct_path, "w", encoding="utf-8") as f:
        json.dump(accounts, f, indent=2)

    txn_df = pd.DataFrame(transactions)
    txn_df.to_csv(txn_csv_path, index=False)
    txn_df.to_parquet(txn_parquet_path, index=False)

    print(f"Generated {len(customers)} customers -> {cust_path}")
    print(f"Generated {len(accounts)} accounts -> {acct_path}")
    print(f"Generated {len(txn_df)} transactions -> {txn_csv_path} & {txn_parquet_path}")


if __name__ == "__main__":
    main()
