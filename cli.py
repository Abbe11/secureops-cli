"""SecureOps CLI — command-line project management for security teams.

An administrator manages analysts (users), assigns them security
engagements (projects), and breaks those into tasks with contributors.

Usage examples:
    python cli.py add-user --name "Alex"
    python cli.py list-users
    python cli.py add-project --user "Alex" --title "Pen Test"
    python cli.py list-projects --user "Alex"
    python cli.py add-task --project "Pen Test" --title "Run Nmap scan"
    python cli.py complete-task --project "Pen Test" --title "Run Nmap scan"
    python cli.py add-contributor --project "Pen Test" --task "Run Nmap scan" --user "Alex"
    python cli.py list-tasks --project "Pen Test"
"""

import argparse

from rich.console import Console
from rich.table import Table

from models.user import User
from models.project import Project
from models.task import Task
from utils.storage import load_data, save_data

console = Console()


# ── Helpers ────────────────────────────────────────────────────────────

def get_users():
    """Load all users as User objects."""
    return [User.from_dict(u) for u in load_data()]


def save_users(users):
    """Persist a list of User objects."""
    save_data([u.to_dict() for u in users])


def find_user(users, name):
    for user in users:
        if user.name == name:
            return user
    return None


def find_project_across_users(users, title):
    """Return (user, project) for the first project matching the title."""
    for user in users:
        project = user.find_project(title)
        if project:
            return user, project
    return None, None


# ── Command handlers ───────────────────────────────────────────────────

def handle_add_user(args):
    users = get_users()
    if find_user(users, args.name):
        console.print(f"[yellow]User '{args.name}' already exists.[/yellow]")
        return
    users.append(User(args.name))
    save_users(users)
    console.print(f"[green]User '{args.name}' added successfully.[/green]")


def handle_list_users(args):
    users = get_users()
    if not users:
        console.print("[yellow]No users found.[/yellow]")
        return
    table = Table(title="Security Analysts")
    table.add_column("Name", style="cyan")
    table.add_column("Projects", style="magenta")
    for user in users:
        table.add_row(user.name, str(len(user.projects)))
    console.print(table)


def handle_add_project(args):
    users = get_users()
    user = find_user(users, args.user)
    if not user:
        console.print(f"[red]Error: user '{args.user}' does not exist.[/red]")
        return
    if user.find_project(args.title):
        console.print(f"[yellow]Project '{args.title}' already exists for {args.user}.[/yellow]")
        return
    user.add_project(Project(args.title, args.user))
    save_users(users)
    console.print(f"[green]Project '{args.title}' added for '{args.user}'.[/green]")


def handle_list_projects(args):
    users = get_users()
    user = find_user(users, args.user)
    if not user:
        console.print(f"[red]Error: user '{args.user}' does not exist.[/red]")
        return
    if not user.projects:
        console.print(f"[yellow]No projects found for {args.user}.[/yellow]")
        return
    table = Table(title=f"Projects owned by {args.user}")
    table.add_column("Title", style="cyan")
    table.add_column("Tasks", style="magenta")
    for project in user.projects:
        table.add_row(project.title, str(len(project.tasks)))
    console.print(table)


def handle_add_task(args):
    users = get_users()
    _, project = find_project_across_users(users, args.project)
    if not project:
        console.print(f"[red]Error: project '{args.project}' does not exist.[/red]")
        return
    if project.find_task(args.title):
        console.print(f"[yellow]Task '{args.title}' already exists.[/yellow]")
        return
    project.add_task(Task(args.title))
    save_users(users)
    console.print(f"[green]Task '{args.title}' added to '{args.project}'.[/green]")


def handle_complete_task(args):
    users = get_users()
    _, project = find_project_across_users(users, args.project)
    if not project:
        console.print(f"[red]Error: project '{args.project}' does not exist.[/red]")
        return
    task = project.find_task(args.title)
    if not task:
        console.print(f"[red]Error: task '{args.title}' not found.[/red]")
        return
    task.mark_complete()
    save_users(users)
    console.print(f"[green]Task '{args.title}' marked as complete.[/green]")


def handle_add_contributor(args):
    users = get_users()
    if not find_user(users, args.user):
        console.print(f"[red]Error: user '{args.user}' does not exist.[/red]")
        return
    _, project = find_project_across_users(users, args.project)
    if not project:
        console.print(f"[red]Error: project '{args.project}' does not exist.[/red]")
        return
    task = project.find_task(args.task)
    if not task:
        console.print(f"[red]Error: task '{args.task}' not found.[/red]")
        return
    task.add_contributor(args.user)
    save_users(users)
    console.print(f"[green]Added '{args.user}' as contributor to '{args.task}'.[/green]")


def handle_list_tasks(args):
    users = get_users()
    _, project = find_project_across_users(users, args.project)
    if not project:
        console.print(f"[red]Error: project '{args.project}' does not exist.[/red]")
        return
    if not project.tasks:
        console.print(f"[yellow]No tasks found in '{args.project}'.[/yellow]")
        return
    table = Table(title=f"Tasks in {args.project}")
    table.add_column("Title", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Contributors", style="magenta")
    for task in project.tasks:
        status = "Done" if task.completed else "Pending"
        contributors = ", ".join(task.contributors) if task.contributors else "-"
        table.add_row(task.title, status, contributors)
    console.print(table)


# ── Argument parser ────────────────────────────────────────────────────

def build_parser():
    parser = argparse.ArgumentParser(
        prog="cli.py",
        description="SecureOps CLI — manage security analysts, projects, and tasks.",
    )
    sub = parser.add_subparsers(dest="command", help="Available commands")

    p = sub.add_parser("add-user", help="Add a new analyst")
    p.add_argument("--name", required=True, help="Analyst name")
    p.set_defaults(func=handle_add_user)

    p = sub.add_parser("list-users", help="List all analysts")
    p.set_defaults(func=handle_list_users)

    p = sub.add_parser("add-project", help="Add a project for an analyst")
    p.add_argument("--user", required=True, help="Owning analyst")
    p.add_argument("--title", required=True, help="Project title")
    p.set_defaults(func=handle_add_project)

    p = sub.add_parser("list-projects", help="List an analyst's projects")
    p.add_argument("--user", required=True, help="Analyst name")
    p.set_defaults(func=handle_list_projects)

    p = sub.add_parser("add-task", help="Add a task to a project")
    p.add_argument("--project", required=True, help="Project title")
    p.add_argument("--title", required=True, help="Task title")
    p.set_defaults(func=handle_add_task)

    p = sub.add_parser("complete-task", help="Mark a task complete")
    p.add_argument("--project", required=True, help="Project title")
    p.add_argument("--title", required=True, help="Task title")
    p.set_defaults(func=handle_complete_task)

    p = sub.add_parser("add-contributor", help="Add a contributor to a task")
    p.add_argument("--project", required=True, help="Project title")
    p.add_argument("--task", required=True, help="Task title")
    p.add_argument("--user", required=True, help="Analyst to add")
    p.set_defaults(func=handle_add_contributor)

    p = sub.add_parser("list-tasks", help="List tasks in a project")
    p.add_argument("--project", required=True, help="Project title")
    p.set_defaults(func=handle_list_tasks)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    if hasattr(args, "func"):
        args.func(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
