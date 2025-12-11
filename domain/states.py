# filename: domain/states.py
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from .factory import OperationType
    from application.services import ImageEditorService


class EditorState(ABC):
    """
    Base state: defines common operations.
    """

    def __init__(self, context: "EditorContext"):
        self.context = context

    @abstractmethod
    def upload_image(self, service: "ImageEditorService", file_storage) -> str:
        raise NotImplementedError

    @abstractmethod
    def apply_operation(
        self,
        service: "ImageEditorService",
        operation_type: "OperationType",
        params: dict,
    ) -> Optional[str]:
        raise NotImplementedError


class EditorContext:
    """
    Context holding current state and image id.
    """

    def __init__(self):
        self.state: EditorState = NoImageState(self)
        self.image_id: Optional[str] = None

    def set_state(self, state: EditorState) -> None:
        self.state = state

    def upload_image(self, service: "ImageEditorService", file_storage) -> str:
        return self.state.upload_image(service, file_storage)

    def apply_operation(
        self,
        service: "ImageEditorService",
        operation_type: "OperationType",
        params: dict,
    ) -> Optional[str]:
        return self.state.apply_operation(service, operation_type, params)


class NoImageState(EditorState):
    """
    No image uploaded yet.
    """

    def upload_image(self, service: "ImageEditorService", file_storage) -> str:
        image_id = service.save_new_image(file_storage)
        self.context.image_id = image_id
        self.context.set_state(ImageLoadedState(self.context))
        return image_id

    def apply_operation(
        self,
        service: "ImageEditorService",
        operation_type: "OperationType",
        params: dict,
    ) -> Optional[str]:
        # Can't apply anything without an image
        return None


class ImageLoadedState(EditorState):
    """
    Image uploaded, can start editing.
    """

    def upload_image(self, service: "ImageEditorService", file_storage) -> str:
        # Replace the existing image
        image_id = service.save_new_image(file_storage)
        self.context.image_id = image_id
        # remain in ImageLoadedState
        return image_id

    def apply_operation(
        self,
        service: "ImageEditorService",
        operation_type: "OperationType",
        params: dict,
    ) -> Optional[str]:
        if self.context.image_id is None:
            return None
        new_path = service.apply_operation(self.context.image_id, operation_type, params)
        self.context.set_state(EditedState(self.context))
        return new_path


class EditedState(EditorState):
    """
    Edits have been applied; we can continue editing.
    """

    def upload_image(self, service: "ImageEditorService", file_storage) -> str:
        image_id = service.save_new_image(file_storage)
        self.context.image_id = image_id
        self.context.set_state(ImageLoadedState(self.context))
        return image_id

    def apply_operation(
        self,
        service: "ImageEditorService",
        operation_type: "OperationType",
        params: dict,
    ) -> Optional[str]:
        if self.context.image_id is None:
            return None
        return service.apply_operation(self.context.image_id, operation_type, params)
