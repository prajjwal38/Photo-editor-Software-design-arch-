# filename: infrastructure/image_repository.py
import os
import json
import uuid


class ImageRepository:
    def __init__(self):
        self.db_path = "image_db.json"

        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, "r") as f:
                    self.db = json.load(f)
            except Exception:
                self.db = {}
        else:
            self.db = {}

        os.makedirs("static/uploads", exist_ok=True)
        os.makedirs("static/processed", exist_ok=True)

    def _save(self):
        with open(self.db_path, "w") as f:
            json.dump(self.db, f, indent=2)

    # ------------------------------------------------------------------
    # Register a newly uploaded image
    # original_path: absolute path like d:\SoftArchProj\static\uploads\2.jpg
    # ------------------------------------------------------------------
    def create(self, original_path: str) -> str:
        image_id = str(uuid.uuid4())

        # store RELATIVE path (from project root)
        rel = os.path.relpath(original_path, start=".").replace("\\", "/")

        self.db[image_id] = {
            "current": rel,
            "history": [rel],
        }
        self._save()
        return image_id

    # ------------------------------------------------------------------
    # Get current (latest) relative path
    # ------------------------------------------------------------------
    def get_current(self, image_id: str) -> str:
        if image_id not in self.db:
            raise KeyError(f"Image not found: {image_id}")
        return self.db[image_id]["current"]

    # Backward compat
    def get_path(self, image_id: str) -> str:
        return self.get_current(image_id)

    def get_current_path(self, image_id: str) -> str:
        return self.get_current(image_id)

    # ------------------------------------------------------------------
    # Add a new processed version
    # new_path may be abs or rel; we normalize to rel
    # ------------------------------------------------------------------
    def add_version(self, image_id: str, new_path: str) -> str:
        if image_id not in self.db:
            raise KeyError(f"Image not found: {image_id}")

        rel = os.path.relpath(new_path, start=".").replace("\\", "/")

        self.db[image_id]["current"] = rel
        self.db[image_id]["history"].append(rel)
        self._save()
        return rel

    # Backward compat for anything calling update()
    def update(self, image_id: str, new_path: str) -> str:
        return self.add_version(image_id, new_path)

    # ------------------------------------------------------------------
    # Undo last edit
    # ------------------------------------------------------------------
    def undo(self, image_id: str) -> str:
        if image_id not in self.db:
            raise KeyError("Image ID missing")

        hist = self.db[image_id]["history"]
        if len(hist) <= 1:
            # only original remains
            self.db[image_id]["current"] = hist[0]
            self._save()
            return hist[0]

        # drop last version
        hist.pop()
        self.db[image_id]["current"] = hist[-1]
        self._save()
        return hist[-1]
