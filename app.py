
from flask import Flask, render_template, request, redirect, url_for
from database import get_db_connection, init_db
from datetime import date
import math

app = Flask(__name__)

init_db()


ALLOWED_CATEGORIES = [
    "Food",
    "Travel",
    "Shopping",
    "Bills",
    "Health",
    "Other"
]


def validate_expense(form):
    title = form.get("title", "").strip()
    amount = form.get("amount", "").strip()
    category = form.get("category", "").strip()
    expense_date = form.get("expense_date", "").strip()
    description = form.get("description", "").strip()

    if not title or not amount or not category or not expense_date:
        return None, "Please fill in all required fields."

    if len(title) > 100:
        return None, "Title cannot exceed 100 characters."

    if len(description) > 500:
        return None, "Description cannot exceed 500 characters."

    if category not in ALLOWED_CATEGORIES:
        return None, "Please select a valid category."

    try:
        amount = float(amount)

        if not math.isfinite(amount) or amount <= 0:
            return None, "Amount must be greater than zero."

    except ValueError:
        return None, "Please enter a valid amount."

    try:
        expense_date = date.fromisoformat(expense_date)

        if expense_date > date.today():
            return None, "Expense date cannot be in the future."

    except ValueError:
        return None, "Please enter a valid date."

    return {
        "title": title,
        "amount": amount,
        "category": category,
        "expense_date": expense_date.isoformat(),
        "description": description
    }, None


@app.route("/")
def index():
    category = request.args.get("category", "").strip()
    start_date = request.args.get("start_date", "").strip()
    end_date = request.args.get("end_date", "").strip()

    if category and category not in ALLOWED_CATEGORIES:
        return "Invalid category selected.", 400

    if start_date:
        try:
            start_date = date.fromisoformat(start_date)

            if start_date > date.today():
                return "Start date cannot be in the future.", 400

        except ValueError:
            return "Invalid start date.", 400

    if end_date:
        try:
            end_date = date.fromisoformat(end_date)

            if end_date > date.today():
                return "End date cannot be in the future.", 400

        except ValueError:
            return "Invalid end date.", 400

    if start_date and end_date and start_date > end_date:
        return "Start date cannot be after end date.", 400

    start_date = start_date.isoformat() if start_date else ""
    end_date = end_date.isoformat() if end_date else ""

    conn = get_db_connection()

    try:
        # Build filters for the expense table
        conditions = []
        params = []

        if category:
            conditions.append("category = ?")
            params.append(category)

        if start_date:
            conditions.append("expense_date >= ?")
            params.append(start_date)

        if end_date:
            conditions.append("expense_date <= ?")
            params.append(end_date)

        query = "SELECT * FROM expenses"

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY expense_date DESC"

        expenses = conn.execute(query, params).fetchall()

        # Overall summary (not affected by filters)
        total_expenses = conn.execute(
            "SELECT COUNT(*) FROM expenses"
        ).fetchone()[0]

        total_amount = conn.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM expenses"
        ).fetchone()[0]

        monthly_amount = conn.execute(
            """
            SELECT COALESCE(SUM(amount), 0)
            FROM expenses
            WHERE strftime('%Y-%m', expense_date)
            = strftime('%Y-%m', 'now', 'localtime')
            """
        ).fetchone()[0]

        category_totals = conn.execute(
            """
            SELECT category, SUM(amount) AS total
            FROM expenses
            GROUP BY category
            ORDER BY total DESC
            """
        ).fetchall()

        categories = conn.execute(
            "SELECT DISTINCT category FROM expenses ORDER BY category"
        ).fetchall()

        return render_template(
            "index.html",
            expenses=expenses,
            total_expenses=total_expenses,
            total_amount=total_amount,
            monthly_amount=monthly_amount,
            category_totals=category_totals,
            categories=categories,
            selected_category=category,
            start_date=start_date,
            end_date=end_date
        )

    finally:
        conn.close()





@app.route("/add", methods=["GET", "POST"])
def add_expense():

    if request.method == "POST":
        data, error = validate_expense(request.form)

        if error:
            return render_template(
                "add_expense.html",
                error=error,
                form_data=request.form
            ), 400

        conn = get_db_connection()

        try:
            conn.execute(
                """
                INSERT INTO expenses
                (title, amount, category, expense_date, description)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    data["title"],
                    data["amount"],
                    data["category"],
                    data["expense_date"],
                    data["description"]
                )
            )

            conn.commit()

        finally:
            conn.close()

        return redirect(url_for("index"))

    return render_template("add_expense.html")



@app.route("/edit/<int:expense_id>", methods=["GET", "POST"])
def edit_expense(expense_id):

    conn = get_db_connection()

    try:
        expense = conn.execute(
            "SELECT * FROM expenses WHERE id = ?",
            (expense_id,)
        ).fetchone()

        if expense is None:
            return "Expense not found", 404

        if request.method == "POST":
            data, error = validate_expense(request.form)

            if error:
                return render_template(
                    "edit_expense.html",
                    expense=expense,
                    error=error,
                    form_data=request.form
                ), 400

            conn.execute(
                """
                UPDATE expenses
                SET title = ?, amount = ?, category = ?,
                    expense_date = ?, description = ?
                WHERE id = ?
                """,
                (
                    data["title"],
                    data["amount"],
                    data["category"],
                    data["expense_date"],
                    data["description"],
                    expense_id
                )
            )

            conn.commit()

            return redirect(url_for("index"))

        return render_template("edit_expense.html", expense=expense)

    finally:
        conn.close()



@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):

    conn = get_db_connection()

    try:
        conn.execute(
            "DELETE FROM expenses WHERE id = ?",
            (expense_id,)
        )

        conn.commit()

    finally:
        conn.close()

    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
