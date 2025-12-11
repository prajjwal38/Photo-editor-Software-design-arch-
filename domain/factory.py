# filename: domain/factory.py
from enum import Enum

from domain.operations import (
    EnhancementOperation,
    BrightnessOperation,
    ContrastOperation,
    FilterOperation,
    MeshRemovalOperation,
    BackgroundRemovalOperation,
    RotateOperation,
    FlipOperation,
    CropOperation,
    ResizeOperation,
    SharpnessOperation,
    SaturationOperation,
    BlurOperation,
    HueOperation,
    SketchOperation,
    VignetteOperation,
    AddTextOperation,
)
from domain.enhancement_strategies import (
    AIEnhancementStrategy,
    FallbackEnhancementStrategy,
)


class OperationType(Enum):
    ENHANCE = "enhance"
    BRIGHTNESS = "brightness"
    CONTRAST = "contrast"
    FILTER = "filter"
    MESH_REMOVAL = "mesh_removal"
    BACKGROUND_REMOVAL = "background_removal"

    ROTATE = "rotate"
    FLIP = "flip"
    CROP = "crop"
    RESIZE = "resize"
    SHARPNESS = "sharpness"
    SATURATION = "saturation"
    BLUR = "blur"
    HUE = "hue"
    SKETCH = "sketch"
    VIGNETTE = "vignette"
    ADD_TEXT = "add_text"


class ImageOperationFactory:
    def create(self, operation_type: OperationType, params: dict):
        if operation_type == OperationType.ENHANCE:
            return EnhancementOperation(
                AIEnhancementStrategy(), FallbackEnhancementStrategy()
            )
        if operation_type == OperationType.BRIGHTNESS:
            return BrightnessOperation(params.get("factor", 1.0))
        if operation_type == OperationType.CONTRAST:
            return ContrastOperation(params.get("factor", 1.0))
        if operation_type == OperationType.FILTER:
            return FilterOperation(params.get("filter_name", "grayscale"))
        if operation_type == OperationType.MESH_REMOVAL:
            return MeshRemovalOperation()
        if operation_type == OperationType.BACKGROUND_REMOVAL:
            return BackgroundRemovalOperation(params.get("threshold", 30))

        if operation_type == OperationType.ROTATE:
            return RotateOperation(params.get("angle", 0))
        if operation_type == OperationType.FLIP:
            return FlipOperation(params.get("mode", "horizontal"))
        if operation_type == OperationType.CROP:
            return CropOperation(
                params.get("x", 0),
                params.get("y", 0),
                params.get("w", 0),
                params.get("h", 0),
            )
        if operation_type == OperationType.RESIZE:
            return ResizeOperation(params.get("width"), params.get("height"))
        if operation_type == OperationType.SHARPNESS:
            return SharpnessOperation(params.get("factor", 1.0))
        if operation_type == OperationType.SATURATION:
            return SaturationOperation(params.get("factor", 1.0))
        if operation_type == OperationType.BLUR:
            return BlurOperation(params.get("radius", 2))
        if operation_type == OperationType.HUE:
            return HueOperation(params.get("shift", 0))

        if operation_type == OperationType.SKETCH:
            return SketchOperation()
        if operation_type == OperationType.VIGNETTE:
            return VignetteOperation()
        if operation_type == OperationType.ADD_TEXT:
            return AddTextOperation(
                params.get("text", ""),
                params.get("x", 50),
                params.get("y", 50),
                params.get("size", 32),
                params.get("color", "#ffffff"),
            )
        if operation_type == OperationType.RESIZE:
            return ResizeOperation(params["width"], params["height"])

        if operation_type == OperationType.CROP:
            return CropOperation(params["x"], params["y"], params["w"], params["h"])

        if operation_type == OperationType.FLIP:
            return FlipOperation(params["mode"])

        if operation_type == OperationType.ROTATE:
            return RotateOperation(params["angle"])

        if operation_type == OperationType.ADD_TEXT:
            return AddTextOperation(
                params["text"],
                params["x"],
                params["y"],
                params["size"],
                params["color"]
            )
    


        raise ValueError(f"Unsupported operation type: {operation_type}")
