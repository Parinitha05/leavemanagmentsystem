import tkinter as tk
from tkinter import messagebox, ttk

from leave_service import LeaveError, LeaveService, VALID_LEAVE_TYPES


class LeaveTrackerApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.service = LeaveService()
        self.root.title("Employee Leave Tracker")
        self.root.geometry("1100x680")
        self.root.minsize(980, 620)
        self.root.configure(bg="#edf3fb")

        self.nav_buttons: dict[str, ttk.Button] = {}
        self.pages: dict[str, tk.Frame] = {}

        self.configure_styles()
        self.build_shell()
        self.show_page("home")

    def configure_styles(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("App.TFrame", background="#edf3fb")
        style.configure("Panel.TFrame", background="#ffffff")
        style.configure("Card.TLabelframe", background="#ffffff", borderwidth=1)
        style.configure("Card.TLabelframe.Label", background="#ffffff", foreground="#22324a")
        style.configure("Treeview", rowheight=28, fieldbackground="#ffffff", background="#ffffff")
        style.configure("Treeview.Heading", background="#d7e4f5", foreground="#1b2b44")
        style.configure("Nav.TButton", font=("Segoe UI", 10), padding=10)

    def build_shell(self) -> None:
        shell = ttk.Frame(self.root, style="App.TFrame")
        shell.pack(fill="both", expand=True)
        shell.grid_columnconfigure(1, weight=1)
        shell.grid_rowconfigure(0, weight=1)

        sidebar = tk.Frame(shell, bg="#173a7a", width=230, padx=18, pady=20)
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)

        tk.Label(
            sidebar,
            text="Leave Manager",
            font=("Segoe UI Semibold", 18),
            fg="white",
            bg="#173a7a",
        ).pack(anchor="w")
        tk.Label(
            sidebar,
            text="Small office leave tracking",
            font=("Segoe UI", 10),
            fg="#cfdcff",
            bg="#173a7a",
        ).pack(anchor="w", pady=(4, 24))

        self.build_nav_button(sidebar, "Home", "home")
        self.build_nav_button(sidebar, "Employees", "employees")
        self.build_nav_button(sidebar, "Leave Requests", "leave")

        content = tk.Frame(shell, bg="#edf3fb", padx=22, pady=22)
        content.grid(row=0, column=1, sticky="nsew")
        content.grid_rowconfigure(0, weight=1)
        content.grid_columnconfigure(0, weight=1)
        self.content = content

        self.pages["home"] = self.build_home_page(content)
        self.pages["employees"] = self.build_employees_page(content)
        self.pages["leave"] = self.build_leave_page(content)

    def build_nav_button(self, parent: tk.Frame, text: str, page_name: str) -> None:
        button = ttk.Button(parent, text=text, style="Nav.TButton", command=lambda: self.show_page(page_name))
        button.pack(fill="x", pady=6)
        self.nav_buttons[page_name] = button

    def show_page(self, page_name: str) -> None:
        for name, page in self.pages.items():
            if name == page_name:
                page.grid(row=0, column=0, sticky="nsew")
            else:
                page.grid_forget()

        for name, button in self.nav_buttons.items():
            button.state(["pressed"] if name == page_name else ["!pressed"])

        self.refresh_views()

    def build_page_container(self, parent: tk.Frame) -> tk.Frame:
        page = tk.Frame(parent, bg="#edf3fb")
        page.grid_rowconfigure(1, weight=1)
        page.grid_columnconfigure(0, weight=1)
        return page

    def build_home_page(self, parent: tk.Frame) -> tk.Frame:
        page = self.build_page_container(parent)

        hero = tk.Frame(page, bg="#2458b8", padx=28, pady=24)
        hero.grid(row=0, column=0, sticky="ew", pady=(0, 18))
        tk.Label(
            hero,
            text="Home",
            font=("Segoe UI Semibold", 22),
            fg="white",
            bg="#2458b8",
        ).pack(anchor="w")
        tk.Label(
            hero,
            text="Use the sections below to manage employees and leave requests on separate pages.",
            font=("Segoe UI", 11),
            fg="#dbe6ff",
            bg="#2458b8",
        ).pack(anchor="w", pady=(6, 0))

        cards = tk.Frame(page, bg="#edf3fb")
        cards.grid(row=1, column=0, sticky="nsew")
        cards.grid_columnconfigure((0, 1, 2), weight=1)
        cards.grid_rowconfigure(1, weight=1)

        self.total_employees_var = tk.StringVar(value="0")
        self.total_requests_var = tk.StringVar(value="0")
        self.total_days_var = tk.StringVar(value="0")

        self.build_stat_card(cards, 0, "Employees", self.total_employees_var, "#ffffff", "#163a74")
        self.build_stat_card(cards, 1, "Leave Requests", self.total_requests_var, "#ffffff", "#0b5c6b")
        self.build_stat_card(cards, 2, "Approved Days", self.total_days_var, "#ffffff", "#8a4a11")

        shortcuts = tk.Frame(cards, bg="#edf3fb")
        shortcuts.grid(row=1, column=0, columnspan=3, sticky="nsew", pady=(18, 0))
        shortcuts.grid_columnconfigure((0, 1), weight=1)

        employee_shortcut = tk.Frame(shortcuts, bg="#ffffff", padx=22, pady=22, highlightbackground="#d7e0ef", highlightthickness=1)
        employee_shortcut.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        tk.Label(employee_shortcut, text="Employees Page", font=("Segoe UI Semibold", 16), bg="#ffffff", fg="#1b2b44").pack(anchor="w")
        tk.Label(
            employee_shortcut,
            text="Add employees and review their total and remaining leave balance.",
            font=("Segoe UI", 10),
            bg="#ffffff",
            fg="#50627c",
            wraplength=320,
            justify="left",
        ).pack(anchor="w", pady=(8, 16))
        ttk.Button(employee_shortcut, text="Open Employees", command=lambda: self.show_page("employees")).pack(anchor="w")

        leave_shortcut = tk.Frame(shortcuts, bg="#ffffff", padx=22, pady=22, highlightbackground="#d7e0ef", highlightthickness=1)
        leave_shortcut.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        tk.Label(leave_shortcut, text="Leave Requests Page", font=("Segoe UI Semibold", 16), bg="#ffffff", fg="#1b2b44").pack(anchor="w")
        tk.Label(
            leave_shortcut,
            text="Create leave requests, validate balances, and view all saved requests in one place.",
            font=("Segoe UI", 10),
            bg="#ffffff",
            fg="#50627c",
            wraplength=320,
            justify="left",
        ).pack(anchor="w", pady=(8, 16))
        ttk.Button(leave_shortcut, text="Open Leave Requests", command=lambda: self.show_page("leave")).pack(anchor="w")

        return page

    def build_stat_card(
        self,
        parent: tk.Frame,
        column: int,
        title: str,
        variable: tk.StringVar,
        bg_color: str,
        accent: str,
    ) -> None:
        card = tk.Frame(parent, bg=bg_color, padx=20, pady=20, highlightbackground="#d7e0ef", highlightthickness=1)
        card.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 9, 0 if column == 2 else 9))
        tk.Label(card, text=title, font=("Segoe UI", 10), fg="#55657d", bg=bg_color).pack(anchor="w")
        tk.Label(card, textvariable=variable, font=("Segoe UI Semibold", 28), fg=accent, bg=bg_color).pack(anchor="w", pady=(12, 0))

    def build_employees_page(self, parent: tk.Frame) -> tk.Frame:
        page = self.build_page_container(parent)

        header = tk.Frame(page, bg="#edf3fb")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        tk.Label(header, text="Employees", font=("Segoe UI Semibold", 22), bg="#edf3fb", fg="#1b2b44").pack(anchor="w")
        tk.Label(
            header,
            text="Add new staff members and track remaining leave balance.",
            font=("Segoe UI", 10),
            bg="#edf3fb",
            fg="#5c6d86",
        ).pack(anchor="w", pady=(4, 0))

        content = tk.Frame(page, bg="#edf3fb")
        content.grid(row=1, column=0, sticky="nsew")
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(0, weight=1)

        form = ttk.LabelFrame(content, text="Add Employee", style="Card.TLabelframe", padding=16)
        form.grid(row=0, column=0, sticky="ns", padx=(0, 12))
        form.grid_columnconfigure(1, weight=1)

        tk.Label(form, text="Name", bg="#ffffff", fg="#22324a", font=("Segoe UI", 10)).grid(row=0, column=0, sticky="w", pady=(0, 10))
        self.name_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.name_var, width=24).grid(row=0, column=1, sticky="ew", pady=(0, 10))

        tk.Label(form, text="Total Leave", bg="#ffffff", fg="#22324a", font=("Segoe UI", 10)).grid(row=1, column=0, sticky="w")
        self.total_leave_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.total_leave_var, width=24).grid(row=1, column=1, sticky="ew")

        ttk.Button(form, text="Add Employee", command=self.handle_add_employee).grid(
            row=2, column=0, columnspan=2, sticky="ew", pady=(14, 0)
        )

        table_card = ttk.LabelFrame(content, text="Employee List", style="Card.TLabelframe", padding=12)
        table_card.grid(row=0, column=1, sticky="nsew")
        table_card.grid_columnconfigure(0, weight=1)
        table_card.grid_rowconfigure(0, weight=1)

        columns = ("id", "name", "total_leave", "remaining")
        self.employee_tree = ttk.Treeview(table_card, columns=columns, show="headings")
        for column, label, width in (
            ("id", "ID", 80),
            ("name", "Name", 220),
            ("total_leave", "Total Leave", 120),
            ("remaining", "Remaining", 120),
        ):
            self.employee_tree.heading(column, text=label)
            self.employee_tree.column(column, width=width, anchor="center")
        self.employee_tree.grid(row=0, column=0, sticky="nsew")

        employee_scrollbar = ttk.Scrollbar(table_card, orient="vertical", command=self.employee_tree.yview)
        self.employee_tree.configure(yscrollcommand=employee_scrollbar.set)
        employee_scrollbar.grid(row=0, column=1, sticky="ns")

        return page

    def build_leave_page(self, parent: tk.Frame) -> tk.Frame:
        page = self.build_page_container(parent)

        header = tk.Frame(page, bg="#edf3fb")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        tk.Label(header, text="Leave Requests", font=("Segoe UI Semibold", 22), bg="#edf3fb", fg="#1b2b44").pack(anchor="w")
        tk.Label(
            header,
            text="Submit leave and automatically reduce the employee's remaining balance.",
            font=("Segoe UI", 10),
            bg="#edf3fb",
            fg="#5c6d86",
        ).pack(anchor="w", pady=(4, 0))

        content = tk.Frame(page, bg="#edf3fb")
        content.grid(row=1, column=0, sticky="nsew")
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(0, weight=1)

        form = ttk.LabelFrame(content, text="Create Leave Request", style="Card.TLabelframe", padding=16)
        form.grid(row=0, column=0, sticky="ns", padx=(0, 12))
        form.grid_columnconfigure(1, weight=1)

        tk.Label(form, text="Employee", bg="#ffffff", fg="#22324a", font=("Segoe UI", 10)).grid(row=0, column=0, sticky="w", pady=(0, 10))
        self.employee_var = tk.StringVar()
        self.employee_combo = ttk.Combobox(form, textvariable=self.employee_var, state="readonly", width=24)
        self.employee_combo.grid(row=0, column=1, sticky="ew", pady=(0, 10))

        tk.Label(form, text="Leave Type", bg="#ffffff", fg="#22324a", font=("Segoe UI", 10)).grid(row=1, column=0, sticky="w", pady=(0, 10))
        self.leave_type_var = tk.StringVar(value=VALID_LEAVE_TYPES[0])
        ttk.Combobox(form, textvariable=self.leave_type_var, values=VALID_LEAVE_TYPES, state="readonly", width=24).grid(
            row=1, column=1, sticky="ew", pady=(0, 10)
        )

        tk.Label(form, text="Start Date", bg="#ffffff", fg="#22324a", font=("Segoe UI", 10)).grid(row=2, column=0, sticky="w", pady=(0, 10))
        self.start_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.start_var, width=24).grid(row=2, column=1, sticky="ew", pady=(0, 10))

        tk.Label(form, text="End Date", bg="#ffffff", fg="#22324a", font=("Segoe UI", 10)).grid(row=3, column=0, sticky="w")
        self.end_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.end_var, width=24).grid(row=3, column=1, sticky="ew")

        ttk.Button(form, text="Save Leave Request", command=self.handle_apply_leave).grid(
            row=4, column=0, columnspan=2, sticky="ew", pady=(14, 0)
        )

        table_card = ttk.LabelFrame(content, text="Saved Requests", style="Card.TLabelframe", padding=12)
        table_card.grid(row=0, column=1, sticky="nsew")
        table_card.grid_columnconfigure(0, weight=1)
        table_card.grid_rowconfigure(0, weight=1)

        columns = ("employee", "type", "start", "end", "days")
        self.leave_tree = ttk.Treeview(table_card, columns=columns, show="headings")
        for column, label, width in (
            ("employee", "Employee", 220),
            ("type", "Type", 100),
            ("start", "Start", 110),
            ("end", "End", 110),
            ("days", "Days", 80),
        ):
            self.leave_tree.heading(column, text=label)
            self.leave_tree.column(column, width=width, anchor="center")
        self.leave_tree.grid(row=0, column=0, sticky="nsew")

        leave_scrollbar = ttk.Scrollbar(table_card, orient="vertical", command=self.leave_tree.yview)
        self.leave_tree.configure(yscrollcommand=leave_scrollbar.set)
        leave_scrollbar.grid(row=0, column=1, sticky="ns")

        return page

    def refresh_views(self) -> None:
        self.service.reload()
        self.refresh_employee_table()
        self.refresh_leave_table()
        self.refresh_employee_options()
        self.refresh_home_stats()

    def refresh_home_stats(self) -> None:
        employees = self.service.list_employees()
        leaves = self.service.list_leaves()
        total_days = sum(leave["days"] for leave in leaves)
        self.total_employees_var.set(str(len(employees)))
        self.total_requests_var.set(str(len(leaves)))
        self.total_days_var.set(str(total_days))

    def refresh_employee_table(self) -> None:
        self.employee_tree.delete(*self.employee_tree.get_children())
        for employee in self.service.list_employees():
            self.employee_tree.insert(
                "",
                "end",
                values=(employee["id"], employee["name"], employee["total_leave"], employee["remaining"]),
            )

    def refresh_leave_table(self) -> None:
        self.leave_tree.delete(*self.leave_tree.get_children())
        for leave in self.service.list_leaves():
            employee_name = self.service.find_employee_name(leave["employee_id"])
            self.leave_tree.insert(
                "",
                "end",
                values=(employee_name, leave["type"], leave["start"], leave["end"], leave["days"]),
            )

    def refresh_employee_options(self) -> None:
        options = [f"{employee['id']} - {employee['name']}" for employee in self.service.list_employees()]
        self.employee_combo["values"] = options
        if options and self.employee_var.get() not in options:
            self.employee_var.set(options[0])
        if not options:
            self.employee_var.set("")

    def handle_add_employee(self) -> None:
        try:
            total_leave = int(self.total_leave_var.get().strip())
            employee = self.service.add_employee(self.name_var.get(), total_leave)
        except ValueError:
            messagebox.showerror("Invalid Input", "Total leave balance must be a whole number.")
            return
        except LeaveError as error:
            messagebox.showerror("Cannot Add Employee", str(error))
            return

        self.name_var.set("")
        self.total_leave_var.set("")
        self.refresh_views()
        messagebox.showinfo("Employee Added", f"{employee['name']} was added with ID {employee['id']}.")

    def handle_apply_leave(self) -> None:
        employee_value = self.employee_var.get().strip()
        if not employee_value:
            messagebox.showerror("Missing Employee", "Add an employee before creating a leave request.")
            return

        employee_id = employee_value.split(" - ", maxsplit=1)[0]
        try:
            leave_request, remaining = self.service.apply_leave(
                employee_id,
                self.leave_type_var.get(),
                self.start_var.get(),
                self.end_var.get(),
            )
        except LeaveError as error:
            messagebox.showerror("Cannot Save Leave", str(error))
            return

        self.start_var.set("")
        self.end_var.set("")
        self.refresh_views()
        messagebox.showinfo(
            "Leave Saved",
            f"{leave_request['days']} day(s) saved successfully. Remaining balance: {remaining}",
        )


def main() -> None:
    root = tk.Tk()
    LeaveTrackerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
