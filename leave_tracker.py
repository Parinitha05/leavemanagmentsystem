from leave_service import LeaveError, LeaveService, VALID_LEAVE_TYPES


def add_employee(service: LeaveService) -> None:
    name = input("Employee name: ").strip()
    if not name:
        print("Name cannot be empty.")
        return

    try:
        total_leave = int(input("Total leave balance: ").strip())
    except ValueError:
        print("Total leave balance must be a whole number.")
        return

    try:
        employee = service.add_employee(name, total_leave)
    except LeaveError as error:
        print(error)
        return

    print(f"Employee added with ID {employee['id']}.")


def apply_leave(service: LeaveService) -> None:
    employee_id = input("Employee ID: ").strip()

    leave_type = input("Leave type (Sick/Casual/Annual): ").strip().title()
    start = input("Start date (YYYY-MM-DD): ").strip()
    end = input("End date (YYYY-MM-DD): ").strip()

    try:
        leave_request, remaining = service.apply_leave(employee_id, leave_type, start, end)
    except LeaveError as error:
        print(error)
        return

    print(
        f"Leave approved and saved for {leave_request['days']} day(s). "
        f"Remaining balance: {remaining}"
    )


def list_employees(service: LeaveService) -> None:
    employees = service.list_employees()
    if not employees:
        print("No employees found.")
        return

    print("\nEmployees")
    print("-" * 50)
    for employee in employees:
        print(
            f"ID: {employee['id']} | "
            f"Name: {employee['name']} | "
            f"Total: {employee['total_leave']} | "
            f"Remaining: {employee['remaining']}"
        )


def list_leaves(service: LeaveService) -> None:
    leaves = service.list_leaves()
    if not leaves:
        print("No leave requests found.")
        return

    print("\nLeave Requests")
    print("-" * 70)
    for leave in leaves:
        employee_name = service.find_employee_name(leave["employee_id"])
        print(
            f"Employee: {employee_name} ({leave['employee_id']}) | "
            f"Type: {leave['type']} | "
            f"Start: {leave['start']} | "
            f"End: {leave['end']} | "
            f"Days: {leave['days']}"
        )


def show_menu() -> None:
    print("\nEmployee Leave Tracker")
    print("1. Add employee")
    print("2. Apply leave")
    print("3. View employees")
    print("4. View leave requests")
    print("5. Exit")


def main() -> None:
    service = LeaveService()

    while True:
        show_menu()
        choice = input("Choose an option: ").strip()

        if choice == "1":
            add_employee(service)
        elif choice == "2":
            apply_leave(service)
        elif choice == "3":
            list_employees(service)
        elif choice == "4":
            list_leaves(service)
        elif choice == "5":
            print("Goodbye.")
            break
        else:
            print("Invalid choice. Select 1 to 5.")


if __name__ == "__main__":
    main()
