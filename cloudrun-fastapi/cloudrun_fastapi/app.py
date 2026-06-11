from fastapi import FastAPI
from sqlalchemy.orm import Session
from http import HTTPStatus
from cloudrun_fastapi.api_models import Message
from cloudrun_fastapi.database_client import DatabaseClient
from cloudrun_fastapi.database_models import Customer, Purchase
from fastapi import Header, HTTPException
from sqlalchemy import func

app = FastAPI()

@app.get("/health_check", status_code=HTTPStatus.OK, response_model=Message)
async def health_check():
    return {"message": "API Activated!"}

@app.get("/customers/revenue/total", status_code=HTTPStatus.OK)
async def get_customer_revenue(cd_customer: str = Header(...)):
    database_client = DatabaseClient()
    with Session(database_client.engine) as session:
        customer = session.query(Customer) \
            .filter_by(cd_customer=cd_customer) \
            .first()
        if not customer:
            raise HTTPException(status_code=HTTPStatus.NOT_FOUND, detail="Customer not found.")
        total_revenue = session.query(
            func.coalesce(func.sum(Purchase.qt_items * Purchase.vl_unit_price), 0)
        ).filter(Purchase.cd_customer == cd_customer).scalar()
    return {
        "cd_customer": customer.cd_customer,
        "nm_customer": customer.nm_customer,
        "total_revenue": float(total_revenue),
    }

@app.get("/customers", status_code=HTTPStatus.OK)
async def get_customers(cd_customer: str = Header(...)):
    database_client = DatabaseClient()
    print(f"GET /customers  [cd_customer={cd_customer}]")
    with Session(database_client.engine) as session:
        result = session.query(Customer) \
            .filter_by(cd_customer=cd_customer) \
            .first()
    return result
