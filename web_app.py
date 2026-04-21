from functools import wraps

from flask import Flask, flash, redirect, render_template, request, session, url_for

from leave_service import DEFAULT_HR_NAME, DEFAULT_HR_USERNAME, LeaveError, LeaveService, VALID_LEAVE_TYPES


app = Flask(__name__)
app.secret_key = "leave-management-secret-key"

def get_current_user() -> dict | None:
    role = session.get("role")
    if role == "hr":
        service = LeaveService()
        hr_account = service.get_hr_account()
        return {"role": "hr", "name": hr_account.get("name", DEFAULT_HR_NAME)}

    if role == "employee":
        employee_id = session.get("employee_id")
        if not employee_id:
            return None

        service = LeaveService()
        employee = service.find_employee(employee_id)
        if employee is None:
            session.clear()
            return None

        return {
            "role": "employee",
            "name": employee["name"],
            "username": employee.get("username", service.default_employee_username(employee["id"])),
            "employee_id": employee["id"],
        }

    return None


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if get_current_user() is None:
            flash("Please sign in first.", "error")
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped_view


def role_required(*allowed_roles):
    def decorator(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            current_user = get_current_user()
            if current_user is None:
                flash("Please sign in first.", "error")
                return redirect(url_for("login"))
            if current_user["role"] not in allowed_roles:
                flash("You do not have access to that page.", "error")
                if current_user["role"] == "hr":
                    return redirect(url_for("home"))
                return redirect(url_for("leaves"))
            return view(*args, **kwargs)

        return wrapped_view

    return decorator


def build_dashboard_context() -> dict:
    service = LeaveService()
    current_user = get_current_user()
    employees = service.list_employees()
    leaves = service.list_leaves()

    if current_user and current_user["role"] == "employee":
        employee_id = current_user["employee_id"]
        employee = service.find_employee(employee_id)
        employees = [employee] if employee else []
        leaves = [leave for leave in leaves if leave["employee_id"] == employee_id]

    approved_leaves = [leave for leave in leaves if leave["status"] == "Approved"]
    pending_leaves = [leave for leave in leaves if leave["status"] == "Pending"]
    rejected_leaves = [leave for leave in leaves if leave["status"] == "Rejected"]
    employee_available_days = {
        employee["id"]: service.available_days_for_employee(employee["id"])
        for employee in employees
    }
    current_employee = employees[0] if current_user and current_user["role"] == "employee" and employees else None

    return {
        "employees": employees,
        "leaves": leaves,
        "pending_leaves": pending_leaves,
        "approved_leaves": approved_leaves,
        "rejected_leaves": rejected_leaves,
        "employee_available_days": employee_available_days,
        "leave_types": VALID_LEAVE_TYPES,
        "total_employees": len(employees),
        "total_requests": len(leaves),
        "total_days": sum(leave["days"] for leave in approved_leaves),
        "total_remaining": sum(employee["remaining"] for employee in employees),
        "pending_requests": len(pending_leaves),
        "approved_requests": len(approved_leaves),
        "rejected_requests": len(rejected_leaves),
        "service": service,
        "current_user": current_user,
        "current_employee": current_employee,
        "hide_shell": False,
    }


@app.route("/login", methods=["GET", "POST"])
def login() -> str:
    current_user = get_current_user()
    if current_user:
        if current_user["role"] == "hr":
            return redirect(url_for("home"))
        return redirect(url_for("leaves"))

    if request.method == "POST":
        login_type = request.form.get("login_type", "")

        if login_type == "hr":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "").strip()
            service = LeaveService()
            if service.verify_hr_credentials(username, password):
                session.clear()
                session["role"] = "hr"
                flash("HR login successful.", "success")
                return redirect(url_for("home"))
            flash("Invalid HR username or password.", "error")

        elif login_type == "employee":
            login_value = request.form.get("employee_login", "").strip()
            password = request.form.get("password", "").strip()
            service = LeaveService()
            employee = service.verify_employee_credentials(login_value, password)
            if employee:
                session.clear()
                session["role"] = "employee"
                session["employee_id"] = employee["id"]
                flash(f"Welcome, {employee['name']}.", "success")
                return redirect(url_for("leaves"))
            flash("Invalid employee username, ID, or password.", "error")

    return render_template(
        "login.html",
        hide_shell=True,
        current_user=None,
        page="login",
        default_hr_username=DEFAULT_HR_USERNAME,
    )


@app.route("/logout")
def logout() -> str:
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))

@app.route("/")
@login_required
@role_required("hr")
def home() -> str:
    return render_template("home.html", page="home", **build_dashboard_context())


@app.route("/employees", methods=["GET", "POST"])
@login_required
@role_required("hr")
def employees():
    service = LeaveService()

    # ADD EMPLOYEE
    if request.method == "POST":
        name = request.form.get("name", "")
        total_leave_raw = request.form.get("total_leave", "").strip()

        try:
            total_leave = int(total_leave_raw)
            employee = service.add_employee(name, total_leave)
            flash(
                f"{employee['name']} added successfully. Default username: {employee['username']}, default password: {service.default_employee_password(employee['id'])}",
                "success",
            )
            return redirect(url_for("employees"))
        except ValueError:
            flash("Total leave must be a number.", "error")
        except LeaveError as e:
            flash(str(e), "error")

    # PAGINATION LOGIC
    page = request.args.get("page", 1, type=int)
    per_page = 5

    all_employees = service.list_employees()
    total = len(all_employees)
    total_pages = max(1, (total + per_page - 1) // per_page)
    page = max(1, min(page, total_pages))

    start = (page - 1) * per_page
    end = start + per_page
    paginated_employees = all_employees[start:end]

    context = build_dashboard_context()
    context.update({
        "employees": paginated_employees,
        "current_page": page,
        "total_pages": total_pages,
    })

    return render_template("employees.html", page="employees", **context)
@app.route("/employees/<employee_id>/delete", methods=["POST"])
@login_required
@role_required("hr")
def delete_employee(employee_id: str):
    service = LeaveService()
    try:
        employee, removed_leave_count = service.delete_employee(employee_id)
        flash(
            f"{employee['name']} was deleted. Removed {removed_leave_count} linked leave request(s).",
            "success",
        )
    except LeaveError as error:
        flash(str(error), "error")

    return redirect(url_for("employees"))

@app.route("/employees/<employee_id>/edit", methods=["GET", "POST"])
@login_required
@role_required("hr")
def edit_employee(employee_id):
    service = LeaveService()
    employee = service.find_employee(employee_id)

    if not employee:
        flash("Employee not found.", "error")
        return redirect(url_for("employees"))

    if request.method == "POST":
        name = request.form.get("name")
        total_leave = request.form.get("total_leave")

        try:
            total_leave = int(total_leave)
            service.update_employee(employee_id, name, total_leave)
            flash("Employee updated successfully.", "success")
            return redirect(url_for("employees"))
        except ValueError:
            flash("Total leave must be a number.", "error")
        except LeaveError as e:
            flash(str(e), "error")

    return render_template(
        "edit_employee.html",
        employee=employee,
        page="employees",
        **build_dashboard_context()
    )
@app.route("/leaves", methods=["GET", "POST"])
@login_required
@role_required("employee")
def leaves() -> str:
    service = LeaveService()
    current_user = get_current_user()
    if request.method == "POST" and current_user:
        leave_type = request.form.get("leave_type", "")
        start = request.form.get("start", "")
        end = request.form.get("end", "")
        try:
            leave_request = service.create_leave_request(current_user["employee_id"], leave_type, start, end)
            flash(f"Leave request #{leave_request['id']} created and marked as pending.", "success")
            return redirect(url_for("leaves"))
        except LeaveError as error:
            flash(str(error), "error")

    return render_template("leaves.html", page="leaves", **build_dashboard_context())


@app.route("/hr")
@login_required
@role_required("hr")
def hr_dashboard() -> str:
    return render_template("hr.html", page="hr", **build_dashboard_context())


@app.route("/account")
@login_required
def account() -> str:
    return render_template("account.html", page="account", **build_dashboard_context())


@app.route("/account/profile", methods=["POST"])
@login_required
def update_profile() -> str:
    service = LeaveService()
    current_user = get_current_user()
    if current_user is None:
        flash("Please sign in first.", "error")
        return redirect(url_for("login"))

    try:
        if current_user["role"] == "hr":
            hr_name = request.form.get("hr_name", "").strip()
            service.update_hr_name(hr_name)
            flash("HR name updated successfully.", "success")
        else:
            username = request.form.get("username", "").strip()
            service.update_employee_username(current_user["employee_id"], username)
            flash("Employee username updated successfully.", "success")
    except LeaveError as error:
        flash(str(error), "error")
    return redirect(url_for("account"))


@app.route("/account/password", methods=["POST"])
@login_required
def update_password() -> str:
    service = LeaveService()
    current_user = get_current_user()
    if current_user is None:
        flash("Please sign in first.", "error")
        return redirect(url_for("login"))

    current_password = request.form.get("current_password", "").strip()
    new_password = request.form.get("new_password", "").strip()
    confirm_password = request.form.get("confirm_password", "").strip()

    if not current_password or not new_password or not confirm_password:
        flash("Please fill in all password fields.", "error")
    elif new_password != confirm_password:
        flash("New password and confirm password must match.", "error")
    else:
        try:
            if current_user["role"] == "hr":
                service.update_hr_password(current_password, new_password)
                flash("HR password updated successfully.", "success")
                return redirect(url_for("account"))

            service.update_employee_password(current_user["employee_id"], current_password, new_password)
            flash("Your password has been updated successfully.", "success")
            return redirect(url_for("account"))
        except LeaveError as error:
            flash(str(error), "error")

    return redirect(url_for("account"))


@app.route("/leaves/<leave_id>/approve", methods=["GET", "POST"])
@login_required
@role_required("hr")
def approve_leave(leave_id: str) -> str:
    service = LeaveService()
    try:
        leave, remaining = service.approve_leave(leave_id)
        flash(
            f"Leave request #{leave['id']} approved. Remaining balance: {remaining}.",
            "success",
        )
    except LeaveError as error:
        flash(str(error), "error")
    return redirect(url_for("hr_dashboard"))


@app.route("/leaves/<leave_id>/reject", methods=["GET", "POST"])
@login_required
@role_required("hr")
def reject_leave(leave_id: str) -> str:
    service = LeaveService()
    try:
        leave = service.reject_leave(leave_id)
        flash(f"Leave request #{leave['id']} rejected.", "success")
    except LeaveError as error:
        flash(str(error), "error")
    return redirect(url_for("hr_dashboard"))


if __name__ == "__main__":
    app.run(debug=True)
