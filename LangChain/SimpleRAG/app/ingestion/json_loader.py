# load the json into 

import json
from pathlib import Path
from typing import Any


class JSONLoader:

    def load(self, file_path: str) -> list[dict[str, Any]]:
        path = Path(file_path)

        try:
            with path.open("r", encoding="utf-8") as file:
                data = json.load(file)

        except FileNotFoundError:
            raise FileNotFoundError(f"JSON file not found: {file_path}")

        except json.JSONDecodeError as error:
            raise ValueError(
                f"Invalid JSON in file {file_path}: {error}"
            )

        if not isinstance(data, list):
            raise ValueError("Expected a JSON list containing interview questions.")

        return data
     