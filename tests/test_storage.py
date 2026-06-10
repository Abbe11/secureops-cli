"""Unit tests for the storage persistence layer."""

import json

import utils.storage as storage
from models.user import User
from models.project import Project
from models.task import Task


def test_save_and_load_roundtrip(tmp_path, monkeypatch):
    # Redirect the data file to a temporary location for the test
    test_file = tmp_path / "data.json"
    monkeypatch.setattr(storage, "DATA_FILE", str(test_file))

    user = User("Alex")
    project = Project("Pen Test", "Alex")
    task = Task("Run Nmap scan")
    project.add_task(task)
    user.add_project(project)

    storage.save_data([user.to_dict()])
    loaded = storage.load_data()

    assert len(loaded) == 1
    assert loaded[0]["name"] == "Alex"
    assert loaded[0]["projects"][0]["title"] == "Pen Test"


def test_load_missing_file_returns_empty(tmp_path, monkeypatch):
    missing = tmp_path / "does_not_exist.json"
    monkeypatch.setattr(storage, "DATA_FILE", str(missing))
    assert storage.load_data() == []


def test_load_corrupt_file_returns_empty(tmp_path, monkeypatch):
    corrupt = tmp_path / "corrupt.json"
    corrupt.write_text("{ this is not valid json")
    monkeypatch.setattr(storage, "DATA_FILE", str(corrupt))
    assert storage.load_data() == []
