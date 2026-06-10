"""Task model — a discrete unit of work within a project."""

from models.entity import Entity


class Task(Entity):
    """A task belonging to a project.

    A task can have multiple contributors (analysts), which together with
    the project relationship gives the many-to-many relationship between
    tasks and users.
    """

    def __init__(self, title, completed=False, contributors=None):
        self.title = title
        self.completed = completed
        self.contributors = contributors if contributors is not None else []

    def mark_complete(self):
        """Mark this task as complete."""
        self.completed = True

    def add_contributor(self, username):
        """Add a contributing analyst to this task (avoids duplicates)."""
        if username not in self.contributors:
            self.contributors.append(username)

    def to_dict(self):
        return {
            "title": self.title,
            "completed": self.completed,
            "contributors": self.contributors,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            title=data["title"],
            completed=data.get("completed", False),
            contributors=data.get("contributors", []),
        )
