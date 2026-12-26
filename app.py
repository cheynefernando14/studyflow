import os
from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

# AI-assisted code: Gemini helped debug the ModuleNotFoundError for this import
from helpers import login_required

app = Flask(__name__)

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///planner.db")
db.execute("PRAGMA foreign_keys = ON")

@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")

        if not username or not password or not confirmation:
            flash("Must provide username and password fields.", "danger")
            return render_template("register.html")

        if password != confirmation:
            flash("Passwords do not match.", "danger")
            return render_template("register.html")

        existing_user = db.execute("SELECT id FROM users WHERE username = ?", username)
        if existing_user:
            flash("Username already exists.", "danger")
            return render_template("register.html")

        hash_pw = generate_password_hash(password)
        user_id = db.execute("INSERT INTO users (username, hash) VALUES (?, ?)", username, hash_pw)

        session["user_id"] = user_id
        flash("Registered successfully!", "success")
        return redirect("/")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""
    session.clear()

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password")

        if not username or not password:
            flash("Must provide username and password.", "danger")
            return render_template("login.html")

        rows = db.execute("SELECT * FROM users WHERE username = ?", username)

        if len(rows) != 1 or not check_password_hash(rows[0]["hash"], password):
            flash("Invalid username and/or password.", "danger")
            return render_template("login.html")

        session["user_id"] = rows[0]["id"]
        return redirect("/")

    return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""
    session.clear()
    return redirect("/login")


@app.route("/subjects")
@login_required
def subjects():
    """Display user's subjects"""
    user_subjects = db.execute(
        "SELECT * FROM subjects WHERE user_id = ? ORDER BY name ASC",
        session["user_id"]
    )
    return render_template("subjects.html", subjects=user_subjects)


@app.route("/add_subject", methods=["POST"])
@login_required
def add_subject():
    """Add a new subject"""
    name = request.form.get("name", "").strip()

    if not name:
        flash("Subject name cannot be empty.", "danger")
        return redirect("/subjects")

    existing = db.execute(
        "SELECT id FROM subjects WHERE user_id = ? AND name = ?",
        session["user_id"], name
    )
    if existing:
        flash("Subject already exists.", "danger")
        return redirect("/subjects")

    db.execute("INSERT INTO subjects (user_id, name) VALUES (?, ?)", session["user_id"], name)
    flash("Subject added!", "success")
    return redirect("/subjects")


@app.route("/")
@app.route("/tasks")
@login_required
def tasks():
    """View active tasks"""
    user_tasks = db.execute(
        """
        SELECT tasks.*, subjects.name AS subject_name
        FROM tasks
        LEFT JOIN subjects ON tasks.subject_id = subjects.id
        WHERE tasks.user_id = ? AND tasks.completed = 0
        ORDER BY tasks.deadline ASC, tasks.priority DESC
        """,
        session["user_id"]
    )
    return render_template("tasks.html", tasks=user_tasks)


@app.route("/add_task", methods=["GET", "POST"])
@login_required
def add_task():
    """Create a new task"""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        subject_id = request.form.get("subject_id")
        deadline = request.form.get("deadline")
        priority_raw = request.form.get("priority")
        estimated_time_raw = request.form.get("estimated_time")

        # Check required fields
        if not name or not deadline or not priority_raw or not estimated_time_raw:
            flash("Please fill in all required fields.", "danger")
            return redirect("/add_task")

        # Validate numeric inputs
        try:
            priority = int(priority_raw)
            estimated_time = int(estimated_time_raw)
        except (ValueError, TypeError):
            flash("Priority and estimated time must be valid numbers.", "danger")
            return redirect("/add_task")

        # Validate priority
        if priority not in [1, 2, 3]:
            flash("Invalid priority.", "danger")
            return redirect("/add_task")

        # Validate estimated time
        if estimated_time <= 0 or estimated_time > 1440:
            flash("Estimated time must be between 1 and 1440 minutes.", "danger")
            return redirect("/add_task")

        # Set subject_id to None if unselected, otherwise verify ownership
        if not subject_id:
            subject_id = None
        else:
            check_sub = db.execute(
                "SELECT id FROM subjects WHERE id = ? AND user_id = ?",
                subject_id, session["user_id"]
            )
            if not check_sub:
                flash("Invalid subject selected.", "danger")
                return redirect("/add_task")

        # Insert task into database
        db.execute(
            """
            INSERT INTO tasks (user_id, subject_id, name, deadline, priority, estimated_time)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            session["user_id"], subject_id, name, deadline, priority, estimated_time
        )

        flash("Task created successfully!", "success")
        return redirect("/tasks")

    user_subjects = db.execute(
        "SELECT * FROM subjects WHERE user_id = ? ORDER BY name ASC",
        session["user_id"]
    )
    return render_template("add_task.html", subjects=user_subjects)


@app.route("/complete_task/<int:task_id>", methods=["POST"])
@login_required
def complete_task(task_id):
    """Mark a task as finished"""
    db.execute(
        "UPDATE tasks SET completed = 1 WHERE id = ? AND user_id = ?",
        task_id, session["user_id"]
    )
    flash("Task marked as completed!", "info")
    return redirect("/tasks")


@app.route("/edit_task/<int:task_id>", methods=["GET", "POST"])
@login_required
def edit_task(task_id):
    # Get the task and make sure it belongs to the logged-in user
    rows = db.execute(
        "SELECT * FROM tasks WHERE id = ? AND user_id = ?",
        task_id,
        session["user_id"]
    )

    if not rows:
        flash("Task not found.", "danger")
        return redirect("/tasks")

    task = rows[0]

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        subject_id = request.form.get("subject_id") or None
        deadline = request.form.get("deadline")
        priority = request.form.get("priority")
        estimated_time = request.form.get("estimated_time")

        # Validate the submitted information
        if not name or not deadline or not priority or not estimated_time:
            flash("Please complete all required fields.", "danger")
            return redirect(f"/edit_task/{task_id}")

        try:
            priority = int(priority)
            estimated_time = int(estimated_time)
        except ValueError:
            flash("Please enter valid numbers.", "danger")
            return redirect(f"/edit_task/{task_id}")

        if priority not in [1, 2, 3]:
            flash("Invalid priority.", "danger")
            return redirect(f"/edit_task/{task_id}")

        if estimated_time < 1 or estimated_time > 1440:
            flash("Estimated time must be between 1 and 1440 minutes.", "danger")
            return redirect(f"/edit_task/{task_id}")

        # Check that the selected subject belongs to the user
        if subject_id:
            subject = db.execute(
                "SELECT id FROM subjects WHERE id = ? AND user_id = ?",
                subject_id,
                session["user_id"]
            )

            if not subject:
                flash("Invalid subject selected.", "danger")
                return redirect(f"/edit_task/{task_id}")

        # Update the task
        db.execute("""
            UPDATE tasks
            SET name = ?, subject_id = ?, deadline = ?,
                priority = ?, estimated_time = ?
            WHERE id = ? AND user_id = ?
        """,
        name, subject_id, deadline, priority, estimated_time,
        task_id, session["user_id"])

        flash("Task updated successfully!", "success")
        return redirect("/tasks")

    subjects = db.execute(
        "SELECT * FROM subjects WHERE user_id = ? ORDER BY name",
        session["user_id"]
    )

    return render_template(
        "edit_task.html",
        task=task,
        subjects=subjects
    )


@app.route("/delete_task/<int:task_id>", methods=["POST"])
@login_required
def delete_task(task_id):
    # Delete only if the task belongs to the logged-in user
    result = db.execute(
        "DELETE FROM tasks WHERE id = ? AND user_id = ?",
        task_id,
        session["user_id"]
    )

    flash("Task deleted successfully.", "success")
    return redirect("/tasks")


# AI-assisted code: The logic for subtracting estimated task durations
# from the available study time was generated/refined with Gemini.

@app.route("/schedule", methods=["GET", "POST"])
@login_required
def schedule():
    """Generate a study schedule based on available time."""

    if request.method == "POST":
        available_time_raw = request.form.get("available_time")

        # Validate available study time
        try:
            available_time = int(available_time_raw)
        except (ValueError, TypeError):
            flash("Please enter a valid number of minutes.", "danger")
            return redirect("/schedule")

        if available_time <= 0 or available_time > 1440:
            flash("Available time must be between 1 and 1440 minutes.", "danger")
            return redirect("/schedule")

        # Retrieve all incomplete tasks, ordered by deadline and priority
        tasks = db.execute(
            """
            SELECT tasks.*, subjects.name AS subject_name
            FROM tasks
            LEFT JOIN subjects ON tasks.subject_id = subjects.id
            WHERE tasks.user_id = ? AND tasks.completed = 0
            ORDER BY tasks.deadline ASC, tasks.priority DESC
            """,
            session["user_id"]
        )

        # Calculate the total time required for all incomplete tasks
        total_required_time = sum(
            task["estimated_time"] for task in tasks
        )

        # Generate a schedule using the existing greedy algorithm
        remaining_time = available_time
        suggested_schedule = []

        for task in tasks:
            if task["estimated_time"] <= remaining_time:
                suggested_schedule.append(task)
                remaining_time -= task["estimated_time"]

            if remaining_time == 0:
                break

        # Identify tasks that could not be scheduled
        scheduled_ids = {
            task["id"] for task in suggested_schedule
        }

        unscheduled_tasks = [
            task for task in tasks
            if task["id"] not in scheduled_ids
        ]

        # Calculate workload information
        scheduled_count = len(suggested_schedule)
        unscheduled_count = len(unscheduled_tasks)

        time_used = available_time - remaining_time

        # Calculate additional time required to complete all tasks
        additional_time = max(
            total_required_time - available_time, 0
        )

        # Determine whether the workload exceeds available time
        workload_exceeds = total_required_time > available_time

        return render_template(
            "schedule.html",
            schedule=suggested_schedule,
            available_time=available_time,
            allocated_time=total_required_time,
            time_used=time_used,
            scheduled_count=scheduled_count,
            unscheduled_count=unscheduled_count,
            unscheduled_tasks=unscheduled_tasks,
            additional_time=additional_time,
            workload_exceeds=workload_exceeds
        )

    return render_template("schedule.html", schedule=None)
