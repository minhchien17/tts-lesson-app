"""Saves the choices made on the Settings page in data/settings.json."""

import json


class SettingsStore:
    def __init__(self, path):
        self.path = path

    def load(self):
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except (FileNotFoundError, ValueError):
            return {}

    def get(self, name, default=None):
        return self.load().get(name, default)

    def set(self, name, value):
        data = self.load()
        if value in (None, ""):
            data.pop(name, None)
        else:
            data[name] = value
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(data, indent=2), encoding="utf-8")
