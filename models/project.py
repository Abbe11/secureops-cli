"""Project model — a security engagement owned by one analyst."""

from models.entity import Entity
from models.task import Task


class Project(Entity):
    """A project (security engagement) owned by a single user.

    A project contains many tasks (one-to-many relationship).
    """

    def __init__(self, title, owner, tasks=None):
        self.title = title
        self.owner = owner  # username of the owning analyst
        self.tasks = tasks if tasks is not None else []

    def add_task(self, task):
        """Add a Task object to this project."""
        self.tasks.append(task)

    def find_task(self, title):
        """Return the task matching the given title, or None."""
        for task in self.tasks:
            if task.title == title:
                return task
        return None

    def to_dict(self):
        return {
            "title": self.title,
            "owner": self.owner,
            "tasks": [task.to_dict() for task in self.tasks],
        }

    @classmethod
    def from_dict(cls, data):
        tasks = [Task.from_dict(t) for t in data.get("tasks", [])]
        return cls(title=data["title"], owner=data["owner"], tasks=tasks)
