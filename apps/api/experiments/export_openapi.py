"""Regenerate the checked-in frontend contract input."""

import json
from pathlib import Path

from classroom.http.main import create_app

output = Path(__file__).resolve().parents[1] / "openapi.json"
schema = json.dumps(create_app().openapi(), indent=2, sort_keys=True)
output.write_text(schema + "\n", encoding="utf-8")
