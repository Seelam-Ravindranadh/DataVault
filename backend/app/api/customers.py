from fastapi import APIRouter, Depends, Query
from app.dependencies import get_current_user

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get("")
def list_customers(search: str | None = Query(None), _: dict = Depends(get_current_user)):
    customers = [
        {"customer_id": "CUST-1001", "customer_name": "Arjun Reddy", "masked_account": "XXXX-4821", "account_type": "SAVINGS", "total_transactions": 42, "total_amount": 185400.50, "account_status": "ACTIVE"},
        {"customer_id": "CUST-1002", "customer_name": "Priya Nair", "masked_account": "XXXX-7392", "account_type": "CURRENT", "total_transactions": 89, "total_amount": 642300.00, "account_status": "ACTIVE"},
        {"customer_id": "CUST-1003", "customer_name": "Vikram Mehta", "masked_account": "XXXX-1104", "account_type": "SAVINGS", "total_transactions": 15, "total_amount": 49200.75, "account_status": "ACTIVE"},
        {"customer_id": "CUST-1004", "customer_name": "Sneha Rao", "masked_account": "XXXX-9056", "account_type": "CURRENT", "total_transactions": 63, "total_amount": 318950.20, "account_status": "INACTIVE"},
    ]
    if search:
        s = search.lower()
        customers = [c for c in customers if s in c["customer_id"].lower() or s in c["customer_name"].lower()]
    return {"items": customers, "total": len(customers)}
