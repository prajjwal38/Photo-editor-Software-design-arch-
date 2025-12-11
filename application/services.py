# filename: application/services.py
import os
import uuid
from PIL import Image

from domain.factory import OperationType


class ImageEditorService:
    def __init__(self, repo, factory):
        self._repo = repo
        self._factory = factory

    def apply_operation(self, image_id: str, op_type: OperationType, params: dict) -> str:
        # Get relative path from repo
        rel_path = self._repo.get_current(image_id)

        # Make it absolute
        abs_path = rel_path
        if not os.path.isabs(abs_path):
            abs_path = os.path.abspath(abs_path)

        img = Image.open(abs_path).convert("RGB")

        operation = self._factory.create(op_type, params)
        result = operation.apply(img)

        # save new processed version
        out_name = f"{image_id}_{op_type.name.lower()}_{uuid.uuid4().hex[:6]}.png"
        out_abs = os.path.join("static", "processed", out_name)
        os.makedirs(os.path.dirname(out_abs), exist_ok=True)
        result.save(out_abs)

        self._repo.add_version(image_id, out_abs)
        return out_abs

    def undo(self, image_id: str) -> str:
        return self._repo.undo(image_id)

    def export(self, image_id: str) -> str:
        rel = self._repo.get_current(image_id)
        if not os.path.isabs(rel):
            return os.path.abspath(rel)
        return rel
