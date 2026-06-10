"""Base Entity class shared by all models.

Provides common serialisation behaviour (to_dict / from_dict) so that
User, Project, and Task can be saved to and loaded from JSON consistently.
This demonstrates inheritance and encapsulation for the OOP criterion.
"""


class Entity:
    """Abstract-ish base class for all domain models."""

    def to_dict(self):
        """Convert the object into a JSON-serialisable dictionary.

        Subclasses override this with their specific fields.
        """
        raise NotImplementedError("Subclasses must implement to_dict()")

    @classmethod
    def from_dict(cls, data):
        """Rebuild an object from a dictionary.

        Subclasses override this with their specific reconstruction logic.
        """
        raise NotImplementedError("Subclasses must implement from_dict()")

    def __repr__(self):
        return f"<{self.__class__.__name__} {self.to_dict()}>"
