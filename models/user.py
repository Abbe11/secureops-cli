"""User model — a security analyst managed by the administrator."""

from models.entity import Entity
from models.project import Project


class User(Entity):
    """A user (security analyst).

    A user owns many projects (one-to-many relationship).
    """

    def __init__(self, name, projects=None):
        self.name = name
        self.projects = projects if projects is not None else []

    def add_project(self, project):
        """Add a Project object owned by this user."""
        self.projects.append(project)

    def find_project(self, title):
        """Return the project matching the given title, or None."""
        for project in self.projects:
            if project.title == title:
                return project
        return None

    def to_dict(self):
        return {
            "name": self.name,
            "projects": [project.to_dict() for project in self.projects],
        }

    @classmethod
    def from_dict(cls, data):
        projects = [Project.from_dict(p) for p in data.get("projects", [])]
        return cls(name=data["name"], projects=projects)
