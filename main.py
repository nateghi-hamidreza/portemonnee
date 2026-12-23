from fastapi import FastAPI, HTTPException

app = FastAPI()

expenses = [
    {"id": 1, "title": "Groceries", "amount": 42.50, "category": "food"},
    {"id": 2, "title": "Train ticket", "amount": 12.80, "category": "transport"},
    {"id": 3, "title": "Coffee", "amount": 3.75, "category": "food"},
]


@app.get("/")
def read_root():
    return {"message": "Welcome to Portemonnee"}


@app.get("/expenses")
def list_expenses():
    return expenses


@app.get("/expenses/{expense_id}")
def get_expense(expense_id: int):
    for expense in expenses:
        if expense["id"] == expense_id:
            return expense
    raise HTTPException(status_code=404, detail="Expense not found")
