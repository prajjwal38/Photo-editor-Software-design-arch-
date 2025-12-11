# filename: domain/entities.py
from dataclasses import dataclass
from typing import List


@dataclass
class EditStep:
    operation_name: str
    params: dict


@dataclass
class Photo:
    """Aggregate root representing a photo and its editing history."""
    id: str
    original_path: str
    current_path: str
    history: List[EditStep]

    def add_step(self, step: EditStep) -> None:
        self.history.append(step)
