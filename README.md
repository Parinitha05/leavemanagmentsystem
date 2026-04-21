# Leave Management System

Small Python app for tracking employee leave balances and leave requests with CLI, desktop GUI, and a styled multi-page web interface.

## Features

- Add employees with an initial leave balance.
- Apply leave using `Sick`, `Casual`, or `Annual`.
- Automatically calculate the number of leave days from start and end date.
- Automatically deduct approved leave from the employee's remaining balance.
- Block requests that exceed the remaining balance.
- Persist all employee and leave data in `leaves.json`.
- Use a Tkinter desktop interface with employee and leave tables.
- Use HTML pages with CSS styling and animations for home, employees, and leave requests.

## Run The Web App

```powershell
python web_app.py
```

Then open `http://127.0.0.1:5000`.

## Run The GUI

```powershell
python leave_tracker_gui.py
```

## Run The CLI

```powershell
python leave_tracker.py
```

## Data Format

```json
{
  "employees": [
    {
      "id": "1",
      "name": "Aditya",
      "total_leave": 20,
      "remaining": 15
    }
  ],
  "leaves": [
    {
      "employee_id": "1",
      "type": "Sick",
      "start": "2025-08-05",
      "end": "2025-08-07",
      "days": 3
    }
  ]
}
```
