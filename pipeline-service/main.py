from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database import get_db, init_db
from models.customer import Customer
from services.ingestion import run_ingestion


@asynccontextmanager
async def lifespan(app: FastAPI):
   
    init_db()
    yield


app = FastAPI(title="Pipeline Service", lifespan=lifespan)



@app.get("/api/health")
def health():
    return {"status": "ok", "service": "pipeline-service"}

@app.post("/api/ingest")
def ingest(db: Session = Depends(get_db)):
    """
    Fetch all customers from Flask mock server (auto-paginating),
    then upsert them into PostgreSQL.
    """
    try:
        result = run_ingestion(db)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/customers")
def get_customers(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    total = db.query(Customer).count()
    offset = (page - 1) * limit
    customers = db.query(Customer).offset(offset).limit(limit).all()

    return {
        "data": [c.to_dict() for c in customers],
        "total": total,
        "page": page,
        "limit": limit,
    }


@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return {"data": customer.to_dict()}
