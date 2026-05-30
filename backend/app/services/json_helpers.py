import json
from typing import Any


def dumps(value: Any) -> str:
    return json.dumps(value, default=str)


def loads(value: str) -> Any:
    return json.loads(value)


def list_to_json(values: list[str]) -> str:
    return json.dumps(values)


def list_from_json(value: str | None) -> list[str]:
    if not value:
        return []
    parsed = json.loads(value)
    return parsed if isinstance(parsed, list) else []

