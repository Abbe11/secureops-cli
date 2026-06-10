"""Unit tests for the SecureOps model classes."""

from models.user import User
from models.project import Project
from models.task import Task


def test_create_user():
    user = User("Alex")
    assert user.name == "Alex"
    assert user.projects == []


def test_create_project():
    project = Project("Pen Test", "Alex")
    assert project.title == "Pen Test"
    assert project.owner == "Alex"
    assert project.tasks == []


def test_create_task():
    task = Task("Run Nmap scan")
    assert task.title == "Run Nmap scan"
    assert task.completed is False
    assert task.contributors == []


def test_add_project_to_user():
    user = User("Alex")
    project = Project("Pen Test", "Alex")
    user.add_project(project)
    assert len(user.projects) == 1
    assert user.find_project("Pen Test") is project


def test_add_task_to_project():
    project = Project("Pen Test", "Alex")
    task = Task("Run Nmap scan")
    project.add_task(task)
    assert len(project.tasks) == 1
    assert project.find_task("Run Nmap scan") is task


def test_mark_task_complete():
    task = Task("Run Nmap scan")
    task.mark_complete()
    assert task.completed is True


def test_add_contributor_many_to_many():
    task = Task("Run Nmap scan")
    task.add_contributor("Alex")
    task.add_contributor("Sam")
    task.add_contributor("Alex")  # duplicate ignored
    assert task.contributors == ["Alex", "Sam"]


def test_user_to_dict_and_from_dict_roundtrip():
    user = User("Alex")
    project = Project("Pen Test", "Alex")
    task = Task("Run Nmap scan")
    task.add_contributor("Alex")
    project.add_task(task)
    user.add_project(project)

    data = user.to_dict()
    rebuilt = User.from_dict(data)

    assert rebuilt.name == "Alex"
    assert rebuilt.projects[0].title == "Pen Test"
    assert rebuilt.projects[0].tasks[0].title == "Run Nmap scan"
    assert rebuilt.projects[0].tasks[0].contributors == ["Alex"]
