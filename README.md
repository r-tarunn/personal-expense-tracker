
# Personal Expense Tracker

A web-based expense management application built using Python, Flask, and SQLite.

## Features

- Add new expenses
- View all recorded expenses
- Edit existing expenses
- Delete expenses
- Filter expenses by category
- Filter expenses by date range
- View total expense count
- View total amount spent
- View current month's spending
- View category-wise spending
- Backend input validation

## Technologies Used

- Python
- Flask
- SQLite
- HTML
- CSS

## Project Structure

```text
expense_tracker/
│
├── app.py
├── database.py
├── requirements.txt
├── .gitignore
├── README.md
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── images/
│       ├── dashboard-top.png
│       ├── dashboard-bottom.png
│       ├── add-expense.png
│       └── edit-expense.png
│
└── templates/
    ├── index.html
    ├── add_expense.html
    └── edit_expense.html
```

## Installation and Setup

1. Clone the repository:

```bash
git clone https://github.com/r-tarunn/personal-expense-tracker.git
```

2. Navigate into the project:

```bash
cd expense_tracker
```

3. Create a virtual environment:

```bash
python3 -m venv venv
```

4. Activate the virtual environment:

```bash
source venv/bin/activate
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Run the application:

```bash
python app.py
```

7. Open your browser:

```text
http://127.0.0.1:5000/
```

## Database

The application uses SQLite to store expense records.

The database is automatically initialized when the application starts.

## Author

Tarun R

## Screenshots

### Dashboard - Top Section
![Dashboard Top](static/images/dashboard-top.png)

### Dashboard - Expense Details
![Dashboard Bottom](static/images/dashboard-bottom.png)

### Add New Expense
![Add Expense](static/images/add-expense.png)

### Edit Expense
![Edit Expense](static/images/edit-expense.png)