import sqlite3

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()


class NewExpense(BaseModel):
    title: str = Field(min_length=1)
    amount: float = Field(gt=0)
    category: str = Field(min_length=1)


expenses = [
    {"id": 1, "title": "Groceries", "amount": 42.50, "category": "food"},
    {"id": 2, "title": "Train ticket", "amount": 12.80, "category": "transport"},
    {"id": 3, "title": "Coffee", "amount": 3.75, "category": "food"},
]
next_id = 4


def connect():
    connection = sqlite3.connect("portemonnee.db")
    connection.row_factory = sqlite3.Row
    return connection


@app.get("/")
def read_root():
    return {"message": "Welcome to Portemonnee"}


@app.get("/expenses")
def list_expenses():
    connection = connect()
    rows = connection.execute(
        "SELECT id, title, amount_cents / 100.0 AS amount, category FROM expenses"
    ).fetchall()
    connection.close()
    return [dict(row) for row in rows]


@app.get("/expenses/{expense_id}")
def get_expense(expense_id: int):
    connection = connect()
    row = connection.execute(
        "SELECT id, title, amount_cents / 100.0 AS amount, category FROM expenses WHERE id = ?",
        (expense_id,),
    ).fetchone()
    connection.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Expense not found")
    return dict(row)


@app.post("/expenses", status_code=201)
def add_expense(new_expense: NewExpense):
    global next_id
    expense = {
        "id": next_id,
        "title": new_expense.title,
        "amount": new_expense.amount,
        "category": new_expense.category,
    }
    expenses.append(expense)
    next_id = next_id + 1
    return expense


@app.put("/expenses/{expense_id}")
def update_expense(expense_id: int, new_data: NewExpense):
    for expense in expenses:
        if expense["id"] == expense_id:
            expense["title"] = new_data.title
            expense["amount"] = new_data.amount
            expense["category"] = new_data.category
            return expense
    raise HTTPException(status_code=404, detail="Expense not found")


@app.delete("/expenses/{expense_id}", status_code=204)
def delete_expense(expense_id: int):
    for expense in expenses:
        if expense["id"] == expense_id:
            expenses.remove(expense)
            return
    raise HTTPException(status_code=404, detail="Expense not found")
