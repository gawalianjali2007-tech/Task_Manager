
import streamlit as st

from database import (
    create_table,
    add_task,
    get_all_tasks,
    delete_task,
    complete_task,
    update_task,
    get_productivity_streak
)

from datetime import date
from quotes import get_daily_quote


# Page configuration
st.set_page_config(
    page_title="Task Manager",
    page_icon="📋",
    layout="wide"
)


# Create database table
create_table()


# Load dark mode styling
with open("style.css") as f:
    st.markdown(
        f"<style>{f.read()}</style>",
        unsafe_allow_html=True
    )


# Main heading
st.title("📋 My Task Manager")
st.caption("Plan your day. Track your progress. Get things done.")


# Daily Motivation
st.info(f"💡 Daily Motivation: {get_daily_quote()}")


# Daily Productivity Streak
streak = get_productivity_streak()
st.metric("🔥 Daily Productivity Streak", f"{streak} Days")

# Upcoming Deadline Reminders
st.divider()
st.header("🔔 Upcoming Deadline Reminders")

reminder_tasks = get_all_tasks()

pending_reminders = [
    task for task in reminder_tasks
    if task["status"] != "Completed"
    and task["due_date"]
]

today_date = date.today()

overdue_reminders = []
today_reminders = []
tomorrow_reminders = []
upcoming_reminders = []

for task in pending_reminders:

    days_left = (
        date.fromisoformat(task["due_date"]) - today_date
    ).days

    if days_left < 0:
        overdue_reminders.append(task)

    elif days_left == 0:
        today_reminders.append(task)

    elif days_left == 1:
        tomorrow_reminders.append(task)

    elif days_left <= 7:
        upcoming_reminders.append(task)


if overdue_reminders:
    st.error("⚠️ Overdue Tasks")

    for task in overdue_reminders:
        st.write(f"• {task['title']} — {task['due_date']}")

if today_reminders:
    st.warning("🔔 Due Today")

    for task in today_reminders:
        st.write(f"• {task['title']}")

if tomorrow_reminders:
    st.info("📅 Due Tomorrow")

    for task in tomorrow_reminders:
        st.write(f"• {task['title']}")

if upcoming_reminders:
    st.info("⏳ Upcoming Within 7 Days")

    for task in upcoming_reminders:
        st.write(f"• {task['title']} — {task['due_date']}")

if not (
    overdue_reminders
    or today_reminders
    or tomorrow_reminders
    or upcoming_reminders
):
    st.success("🎉 No upcoming deadlines. You're all caught up!")

st.divider()


# Dashboard statistics
tasks = get_all_tasks()

total_tasks = len(tasks)

completed_tasks = sum(
    1 for task in tasks
    if task["status"] == "Completed"
)

pending_tasks = total_tasks - completed_tasks

today = date.today().isoformat()

overdue_tasks = sum(
    1 for task in tasks
    if task["status"] != "Completed"
    and task["due_date"]
    and task["due_date"] < today
)

completion_rate = (
    (completed_tasks / total_tasks) * 100
    if total_tasks > 0 else 0
)


st.divider()
st.subheader("📊 Productivity Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Tasks", total_tasks)
col2.metric("Completed", completed_tasks)
col3.metric("Pending", pending_tasks)
col4.metric("Overdue", overdue_tasks)

st.progress(completion_rate / 100)

st.caption(
    f"Overall Completion: {completion_rate:.1f}%"
)

st.divider()


# Add Task Section
st.header("➕ Add a New Task")

with st.form("task_form"):

    title = st.text_input("Task Title")

    description = st.text_area("Description")

    col1, col2, col3 = st.columns(3)

    with col1:
        category = st.selectbox(
            "Category",
            ["Study", "Personal", "Work", "Other"]
        )

    with col2:
        priority = st.selectbox(
            "Priority",
            ["Low", "Medium", "High"]
        )

    with col3:
        due_date = st.date_input(
            "Deadline",
            value=date.today()
        )

    submitted = st.form_submit_button("Add Task")

    if submitted:

        if title.strip():

            add_task(
                title,
                description,
                category,
                priority,
                due_date.isoformat()
            )

            st.success("Task added successfully!")
            st.rerun()

        else:
            st.warning("Please enter a task title.")


st.divider()


# Calendar View
st.header("📅 Calendar View")

selected_date = st.date_input(
    "Select a date to view tasks",
    value=date.today(),
    key="calendar_date"
)

calendar_tasks = [
    task for task in get_all_tasks()
    if task["due_date"] == selected_date.isoformat()
]

if calendar_tasks:

    st.subheader(
        f"Tasks for {selected_date.strftime('%d %B %Y')}"
    )

    for task in calendar_tasks:

        st.write(f"📌 **{task['title']}**")

        if task["status"] == "Completed":
            st.success("Completed")
        else:
            st.warning("Pending")

        st.caption(
            f"Category: {task['category']} | "
            f"Priority: {task['priority']}"
        )

else:
    st.info("No tasks scheduled for this date.")


st.divider()


# My Tasks Section
# Smart Scheduling
st.divider()
st.header("🧠 Smart Schedule")
st.caption("Automatically recommends which task to complete first.")

pending_schedule = [
    task for task in get_all_tasks()
    if task["status"] != "Completed"
]

priority_order = {
    "High": 1,
    "Medium": 2,
    "Low": 3
}

pending_schedule.sort(
    key=lambda task: (
        task["due_date"] or "9999-12-31",
        priority_order.get(task["priority"], 2)
    )
)

if pending_schedule:

    st.write("📌 Recommended task order:")

    for index, task in enumerate(pending_schedule, start=1):

        st.write(
            f"**{index}. {task['title']}**"
        )

        st.caption(
            f"Priority: {task['priority']} | "
            f"Deadline: {task['due_date'] or 'Not set'}"
        )

else:
    st.success("All tasks are completed! 🎉")

st.divider()
st.header("📝 My Tasks")

tasks = get_all_tasks()

search = st.text_input(
    "🔍 Search tasks",
    placeholder="Search by task title..."
)


# Filters
col1, col2, col3 = st.columns(3)

with col1:
    status_filter = st.selectbox(
        "Filter by Status",
        ["All", "Pending", "Completed"]
    )

with col2:
    priority_filter = st.selectbox(
        "Filter by Priority",
        ["All", "High", "Medium", "Low"]
    )

with col3:
    sort_option = st.selectbox(
        "Sort Tasks",
        ["Newest First", "Oldest First", "Deadline"]
    )


# Apply filters
filtered_tasks = list(tasks)

if search:
    filtered_tasks = [
        task for task in filtered_tasks
        if search.lower() in task["title"].lower()
    ]

if status_filter != "All":
    filtered_tasks = [
        task for task in filtered_tasks
        if task["status"] == status_filter
    ]

if priority_filter != "All":
    filtered_tasks = [
        task for task in filtered_tasks
        if task["priority"] == priority_filter
    ]


# Sorting
if sort_option == "Newest First":

    filtered_tasks.sort(
        key=lambda task: task["id"],
        reverse=True
    )

elif sort_option == "Oldest First":

    filtered_tasks.sort(
        key=lambda task: task["id"]
    )

else:

    filtered_tasks.sort(
        key=lambda task: task["due_date"] or "9999-12-31"
    )


# Display task cards
if not tasks:

    st.info("No tasks yet. Add your first task above!")

elif not filtered_tasks:

    st.info("No matching tasks found.")

else:

    for task in filtered_tasks:

        with st.container(border=True):

            col1, col2 = st.columns([4, 1])

            with col1:

                st.subheader(task["title"])

                st.write(
                    task["description"] or "No description"
                )

                st.caption(
                    f"Category: {task['category']}"
                )


                # Priority display
                if task["priority"] == "High":

                    st.error("🔴 High Priority")

                elif task["priority"] == "Medium":

                    st.warning("🟡 Medium Priority")

                else:

                    st.success("🟢 Low Priority")


                # Deadline display
                st.caption(
                    f"📅 Deadline: {task['due_date']}"
                )


                # Deadline Reminders
                if (
                    task["status"] != "Completed"
                    and task["due_date"]
                ):

                    days_left = (
                        date.fromisoformat(task["due_date"])
                        - date.today()
                    ).days

                    if days_left < 0:

                        st.error("⚠️ This task is overdue!")

                    elif days_left == 0:

                        st.warning("🔔 Deadline is today!")

                    elif days_left == 1:

                        st.warning("🔔 Deadline is tomorrow!")

                    elif days_left == 2:

                        st.info("⏳ Deadline is approaching!")


                # Task Status
                if task["status"] == "Completed":

                    st.success("Completed")

                else:

                    st.warning("Pending")


            # Task Actions
            with col2:

                # Complete Task
                if task["status"] != "Completed":

                    if st.button(
                        "Complete",
                        key=f"complete_{task['id']}"
                    ):

                        complete_task(task["id"])
                        st.rerun()


                # Edit Task
                with st.expander("✏️ Edit Task"):

                    edit_title = st.text_input(
                        "Edit Title",
                        value=task["title"],
                        key=f"edit_title_{task['id']}"
                    )

                    edit_description = st.text_area(
                        "Edit Description",
                        value=task["description"] or "",
                        key=f"edit_desc_{task['id']}"
                    )

                    edit_category = st.selectbox(
                        "Edit Category",
                        ["Study", "Personal", "Work", "Other"],
                        index=(
                            ["Study", "Personal", "Work", "Other"].index(
                                task["category"]
                            )
                            if task["category"] in [
                                "Study", "Personal", "Work", "Other"
                            ]
                            else 0
                        ),
                        key=f"edit_cat_{task['id']}"
                    )

                    edit_priority = st.selectbox(
                        "Edit Priority",
                        ["Low", "Medium", "High"],
                        index=["Low", "Medium", "High"].index(
                            task["priority"]
                        ),
                        key=f"edit_priority_{task['id']}"
                    )

                    edit_due_date = st.date_input(
                        "Edit Deadline",
                        value=date.fromisoformat(task["due_date"]),
                        key=f"edit_date_{task['id']}"
                    )


                    if st.button(
                        "Save Changes",
                        key=f"save_{task['id']}"
                    ):

                        if edit_title.strip():

                            update_task(
                                task["id"],
                                edit_title,
                                edit_description,
                                edit_category,
                                edit_priority,
                                edit_due_date.isoformat()
                            )

                            st.success("Task updated!")
                            st.rerun()

                        else:
                            st.warning("Task title cannot be empty.")


                # Delete Task
                if st.button(
                    "Delete",
                    key=f"delete_{task['id']}"
                ):

                    delete_task(task["id"])
                    st.rerun()
