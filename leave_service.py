import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from werkzeug.security import check_password_hash, generate_password_hash

DATE_FORMAT = "%Y-%m-%d"
VALID_LEAVE_TYPES = ("Sick", "Casual", "Annual")
DEFAULT_HR_USERNAME = "hr"
DEFAULT_HR_PASSWORD = "hr123"
DEFAULT_HR_NAME = "HR Manager"


class LeaveError(Exception):
    """Raised when a leave operation cannot be completed."""


@dataclass
class LeaveRequest:
    request_id: str
    employee_id: str
    leave_type: str
    start: str
    end: str
    days: int
    status: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.request_id,
            "employee_id": self.employee_id,
            "type": self.leave_type,
            "start": self.start,
            "end": self.end,
            "days": self.days,
            "status": self.status,
        }


class LeaveService:
    def __init__(self, data_file: Path | None = None) -> None:
        self.data_file = data_file or Path(__file__).with_name("leaves.json")
        self.data = self.load_data()
        if self.normalize_data():
            self.save_data()

    # ---------------- DATA HANDLING ----------------

    def load_data(self) -> dict[str, list[dict[str, Any]]]:
        if not self.data_file.exists():
            return {"employees": [], "leaves": [], "hr_account": {}}

        with self.data_file.open("r", encoding="utf-8") as file:
            return json.load(file)

    def save_data(self) -> None:
        with self.data_file.open("w", encoding="utf-8") as file:
            json.dump(self.data, file, indent=2)

    def reload(self) -> None:
        self.data = self.load_data()
        if self.normalize_data():
            self.save_data()

    def normalize_data(self) -> bool:
        changed = False
        if "employees" not in self.data:
            self.data["employees"] = []
            changed = True
        if "leaves" not in self.data:
            self.data["leaves"] = []
            changed = True
        if "hr_account" not in self.data:
            self.data["hr_account"] = {}
            changed = True

        hr_account = self.data["hr_account"]
        if hr_account.get("username") != DEFAULT_HR_USERNAME:
            hr_account["username"] = DEFAULT_HR_USERNAME
            changed = True
        if not hr_account.get("name"):
            hr_account["name"] = DEFAULT_HR_NAME
            changed = True
        if "password_hash" not in hr_account:
            hr_account["password_hash"] = generate_password_hash(DEFAULT_HR_PASSWORD)
            changed = True

        for index, leave in enumerate(self.data["leaves"], start=1):
            if "id" not in leave:
                leave["id"] = str(index)
                changed = True
            if "status" not in leave:
                leave["status"] = "Approved"
                changed = True

        for employee in self.data["employees"]:
            if "username" not in employee or not str(employee["username"]).strip():
                employee["username"] = self.default_employee_username(employee["id"])
                changed = True
            if "password_hash" not in employee:
                employee["password_hash"] = generate_password_hash(self.default_employee_password(employee["id"]))
                changed = True
        return changed

    def default_employee_password(self, employee_id: str) -> str:
        return f"emp{employee_id}123"

    def default_employee_username(self, employee_id: str) -> str:
        return f"emp{employee_id}"

    def get_hr_account(self) -> dict[str, Any]:
        return self.data["hr_account"]

    # ---------------- EMPLOYEE METHODS ----------------

    def list_employees(self) -> list[dict[str, Any]]:
        return self.data["employees"]

    def generate_employee_id(self) -> str:
        employees = self.data["employees"]
        if not employees:
            return "1"
        return str(max(int(emp["id"]) for emp in employees) + 1)

    def find_employee(self, employee_id: str) -> dict[str, Any] | None:
        return next((emp for emp in self.data["employees"] if emp["id"] == employee_id), None)

    def find_employee_by_login(self, login_value: str) -> dict[str, Any] | None:
        login_value = login_value.strip().lower()
        return next(
            (
                employee
                for employee in self.data["employees"]
                if employee["id"] == login_value
                or str(employee.get("username", "")).strip().lower() == login_value
            ),
            None,
        )

    def find_employee_name(self, employee_id: str) -> str:
        emp = self.find_employee(employee_id)
        return emp["name"] if emp else "Unknown"

    def add_employee(self, name: str, total_leave: int) -> dict[str, Any]:
        name = name.strip()
        if not name:
            raise LeaveError("Name cannot be empty.")

        if total_leave < 0:
            raise LeaveError("Total leave cannot be negative.")

        employee_id = self.generate_employee_id()
        employee = {
            "id": employee_id,
            "name": name,
            "username": self.default_employee_username(employee_id),
            "total_leave": total_leave,
            "remaining": total_leave,
            "password_hash": generate_password_hash(self.default_employee_password(employee_id)),
        }

        self.data["employees"].append(employee)
        self.save_data()
        return employee

    def update_employee(self, employee_id: str, name: str, total_leave: int) -> dict[str, Any]:
        employee = self.find_employee(employee_id)

        if not employee:
            raise LeaveError("Employee not found.")

        name = name.strip()
        if not name:
            raise LeaveError("Name cannot be empty.")

        if total_leave < 0:
            raise LeaveError("Total leave cannot be negative.")

        # calculate used leave
        used_leave = employee["total_leave"] - employee["remaining"]

        if total_leave < used_leave:
            raise LeaveError("Total leave cannot be less than already used leave.")

        employee["name"] = name
        employee["total_leave"] = total_leave
        employee["remaining"] = total_leave - used_leave

        self.save_data()
        return employee

    def verify_hr_credentials(self, username: str, password: str) -> bool:
        hr_account = self.data["hr_account"]
        return (
            username == hr_account.get("username", DEFAULT_HR_USERNAME)
            and check_password_hash(hr_account["password_hash"], password)
        )

    def verify_employee_credentials(self, login_value: str, password: str) -> dict[str, Any] | None:
        employee = self.find_employee_by_login(login_value)
        if not employee:
            return None
        if not check_password_hash(employee["password_hash"], password):
            return None
        return employee

    def update_employee_username(self, employee_id: str, username: str) -> dict[str, Any]:
        employee = self.find_employee(employee_id)
        if not employee:
            raise LeaveError("Employee not found.")

        username = username.strip()
        if not username:
            raise LeaveError("Username cannot be empty.")

        normalized_username = username.lower()
        for other_employee in self.data["employees"]:
            if other_employee["id"] != employee_id and str(other_employee.get("username", "")).strip().lower() == normalized_username:
                raise LeaveError("That username is already in use.")

        employee["username"] = username
        self.save_data()
        return employee

    def update_hr_password(self, current_password: str, new_password: str) -> None:
        hr_account = self.data["hr_account"]
        if not check_password_hash(hr_account["password_hash"], current_password):
            raise LeaveError("Current HR password is incorrect.")
        self.validate_password(new_password)
        hr_account["password_hash"] = generate_password_hash(new_password)
        self.save_data()

    def update_hr_name(self, name: str) -> dict[str, Any]:
        name = name.strip()
        if not name:
            raise LeaveError("HR name cannot be empty.")
        hr_account = self.data["hr_account"]
        hr_account["name"] = name
        self.save_data()
        return hr_account

    def update_employee_password(self, employee_id: str, current_password: str, new_password: str) -> dict[str, Any]:
        employee = self.find_employee(employee_id)
        if not employee:
            raise LeaveError("Employee not found.")
        if not check_password_hash(employee["password_hash"], current_password):
            raise LeaveError("Current password is incorrect.")
        self.validate_password(new_password)
        employee["password_hash"] = generate_password_hash(new_password)
        self.save_data()
        return employee

    def validate_password(self, password: str) -> None:
        password = password.strip()
        if len(password) < 5:
            raise LeaveError("Password must be at least 5 characters long.")

    def delete_employee(self, employee_id: str) -> tuple[dict[str, Any], int]:
        employee = self.find_employee(employee_id)

        if not employee:
            raise LeaveError("Employee not found.")

        removed_leave_count = sum(
            1 for leave in self.data["leaves"]
            if leave["employee_id"] == employee["id"]
        )

        self.data["employees"] = [
            emp for emp in self.data["employees"]
            if emp["id"] != employee["id"]
        ]

        self.data["leaves"] = [
            leave for leave in self.data["leaves"]
            if leave["employee_id"] != employee["id"]
        ]

        self.save_data()
        return employee, removed_leave_count

    # ---------------- LEAVE METHODS ----------------

    def list_leaves(self) -> list[dict[str, Any]]:
        return self.data["leaves"]

    def generate_leave_id(self) -> str:
        leaves = self.data["leaves"]
        if not leaves:
            return "1"
        return str(max(int(l["id"]) for l in leaves) + 1)

    def find_leave(self, leave_id: str) -> dict[str, Any] | None:
        return next((l for l in self.data["leaves"] if l["id"] == leave_id), None)

    def calculate_days(self, start: str, end: str) -> int:
        try:
            start_date = datetime.strptime(start, DATE_FORMAT)
            end_date = datetime.strptime(end, DATE_FORMAT)
        except ValueError:
            raise LeaveError(f"Dates must be in {DATE_FORMAT} format.")

        delta = (end_date - start_date).days + 1
        if delta <= 0:
            raise LeaveError("End date must be after start date.")

        return delta

    def pending_days_for_employee(self, employee_id: str) -> int:
        return sum(
            leave["days"]
            for leave in self.data["leaves"]
            if leave["employee_id"] == employee_id and leave["status"] == "Pending"
        )

    def available_days_for_employee(self, employee_id: str) -> int:
        employee = self.find_employee(employee_id)

        if not employee:
            raise LeaveError("Employee not found.")

        return employee["remaining"] - self.pending_days_for_employee(employee_id)

    def create_leave_request(self, employee_id: str, leave_type: str, start: str, end: str) -> dict[str, Any]:
        employee = self.find_employee(employee_id)

        if not employee:
            raise LeaveError("Employee not found.")

        leave_type = leave_type.strip().title()
        if leave_type not in VALID_LEAVE_TYPES:
            raise LeaveError("Invalid leave type.")

        days = self.calculate_days(start.strip(), end.strip())
        available_days = self.available_days_for_employee(employee_id)

        if days > available_days:
            raise LeaveError(f"Only {available_days} day(s) available.")

        leave = LeaveRequest(
            request_id=self.generate_leave_id(),
            employee_id=employee_id,
            leave_type=leave_type,
            start=start,
            end=end,
            days=days,
            status="Pending",
        )

        leave_data = leave.to_dict()
        self.data["leaves"].append(leave_data)
        self.save_data()

        return leave_data

    def approve_leave(self, leave_id: str) -> tuple[dict[str, Any], int]:
        leave = self.find_leave(leave_id)

        if not leave:
            raise LeaveError("Leave not found.")

        if leave["status"] != "Pending":
            raise LeaveError("Only pending requests can be approved.")

        employee = self.find_employee(leave["employee_id"])

        if not employee:
            raise LeaveError("Employee not found.")

        if leave["days"] > employee["remaining"]:
            raise LeaveError("Insufficient balance.")

        employee["remaining"] -= leave["days"]
        leave["status"] = "Approved"

        self.save_data()
        return leave, employee["remaining"]

    def reject_leave(self, leave_id: str) -> dict[str, Any]:
        leave = self.find_leave(leave_id)

        if not leave:
            raise LeaveError("Leave not found.")

        if leave["status"] != "Pending":
            raise LeaveError("Only pending requests can be rejected.")

        leave["status"] = "Rejected"
        self.save_data()

        return leave
