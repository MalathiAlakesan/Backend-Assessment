import os
import requests
from datetime import datetime, date
from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert as pg_insert
from models.customer import Customer

MOCK_SERVER_URL = os.getenv("MOCK_SERVER_URL", "http://mock-server:5000")


def fetch_all_customers_from_flask() -> list[dict]:
    """
    Fetch every customer from Flask, handling pagination automatically.
    Keeps requesting pages until all records are retrieved.
    """
    all_customers = []
    page = 1
    limit = 10

    while True:
        url = f"{MOCK_SERVER_URL}/api/customers"
        response = requests.get(url, params={"page": page, "limit": limit}, timeout=10)
        response.raise_for_status()

        payload = response.json()
        batch = payload.get("data", [])
        total = payload.get("total", 0)

        all_customers.extend(batch)

 
        if len(all_customers) >= total or len(batch) == 0:
            break

        page += 1

    return all_customers


def parse_customer(raw: dict) -> dict:
    """Convert raw JSON fields to proper Python types."""
    dob = raw.get("date_of_birth")
    created = raw.get("created_at")

    return {
        "customer_id": raw["customer_id"],
        "first_name": raw["first_name"],
        "last_name": raw["last_name"],
        "email": raw["email"],
        "phone": raw.get("phone"),
        "address": raw.get("address"),
        "date_of_birth": date.fromisoformat(dob) if dob else None,
        "account_balance": Decimal(str(raw["account_balance"])) if raw.get("account_balance") is not None else None,
        "created_at": datetime.fromisoformat(created.replace("Z", "+00:00")) if created else None,
    }


def upsert_customers(db: Session, customers: list[dict]) -> int:
    """
    Upsert customers into PostgreSQL.
    If customer_id already exists → update. Otherwise → insert.
    """
    if not customers:
        return 0

    parsed = [parse_customer(c) for c in customers]

    # PostgreSQL upsert using ON CONFLICT DO UPDATE
    stmt = pg_insert(Customer).values(parsed)
    stmt = stmt.on_conflict_do_update(
        index_elements=["customer_id"],
        set_={
            "first_name": stmt.excluded.first_name,
            "last_name": stmt.excluded.last_name,
            "email": stmt.excluded.email,
            "phone": stmt.excluded.phone,
            "address": stmt.excluded.address,
            "date_of_birth": stmt.excluded.date_of_birth,
            "account_balance": stmt.excluded.account_balance,
            "created_at": stmt.excluded.created_at,
        }
    )

    db.execute(stmt)
    db.commit()

    return len(parsed)


def run_ingestion(db: Session) -> dict:
    """Full ingestion pipeline: fetch → parse → upsert."""
    customers = fetch_all_customers_from_flask()
    count = upsert_customers(db, customers)
    return {"status": "success", "records_processed": count}
