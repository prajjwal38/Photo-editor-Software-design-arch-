# domain/history.py
class HistoryManager:
    def __init__(self):
        self.history = {}  # image_id -> [paths]

    def push(self, image_id, path):
        if image_id not in self.history:
            self.history[image_id] = []
        self.history[image_id].append(path)

    def undo(self, image_id):
        if image_id not in self.history or len(self.history[image_id]) < 2:
            return None  # Nothing to undo
        self.history[image_id].pop()  # Remove last change
        return self.history[image_id][-1]  # Return previous version
