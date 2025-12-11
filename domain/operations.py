# filename: domain/operations.py
from PIL import (
    Image,
    ImageEnhance,
    ImageFilter,
    ImageDraw,
    ImageFont,
)
import colorsys


class BaseOperation:
    def apply(self, image: Image.Image):
        raise NotImplementedError


# ===== Existing core operations =====

class EnhancementOperation(BaseOperation):
    def __init__(self, ai_strategy, fallback_strategy):
        self.ai = ai_strategy
        self.fallback = fallback_strategy

    def apply(self, image):
        try:
            return self.ai.enhance(image)
        except Exception:
            return self.fallback.enhance(image)


class BrightnessOperation(BaseOperation):
    def __init__(self, factor):
        self.factor = float(factor)

    def apply(self, image):
        return ImageEnhance.Brightness(image).enhance(self.factor)


class ContrastOperation(BaseOperation):
    def __init__(self, factor):
        self.factor = float(factor)

    def apply(self, image):
        return ImageEnhance.Contrast(image).enhance(self.factor)


class FilterOperation(BaseOperation):
    def __init__(self, name):
        self.name = name

    def apply(self, image):
        if self.name == "grayscale":
            return image.convert("L").convert("RGB")

        if self.name == "sepia":
            img = image.convert("RGB")
            px = img.load()
            w, h = img.size
            for y in range(h):
                for x in range(w):
                    r, g, b = px[x, y]
                    tr = int(0.393 * r + 0.769 * g + 0.189 * b)
                    tg = int(0.349 * r + 0.686 * g + 0.168 * b)
                    tb = int(0.272 * r + 0.534 * g + 0.131 * b)
                    px[x, y] = (min(255, tr), min(255, tg), min(255, tb))
            return img

        if self.name == "blur":
            return image.filter(ImageFilter.BLUR)

        return image


class MeshRemovalOperation(BaseOperation):
    def apply(self, image):
        return image.filter(ImageFilter.MedianFilter(size=3))


class BackgroundRemovalOperation(BaseOperation):
    def __init__(self, threshold):
        self.threshold = threshold

    def apply(self, image):
        img = image.convert("RGB")
        px = img.load()
        w, h = img.size
        t = self.threshold
        for y in range(h):
            for x in range(w):
                r, g, b = px[x, y]
                if r > 255 - t and g > 255 - t and b > 255 - t:
                    px[x, y] = (255, 255, 255)
        return img


# ===== Option D operations =====

class RotateOperation(BaseOperation):
    def __init__(self, angle):
        self.angle = float(angle)

    def apply(self, image):
        return image.rotate(self.angle, expand=True)


class FlipOperation(BaseOperation):
    def __init__(self, mode):
        self.mode = mode

    def apply(self, image):
        if self.mode == "horizontal":
            return image.transpose(Image.FLIP_LEFT_RIGHT)
        return image.transpose(Image.FLIP_TOP_BOTTOM)


class CropOperation(BaseOperation):
    def __init__(self, x, y, w, h):
        self.box = (int(x), int(y), int(x + w), int(y + h))

    def apply(self, image):
        return image.crop(self.box)


class ResizeOperation(BaseOperation):
    def __init__(self, width, height):
        self.w = int(width)
        self.h = int(height)

    def apply(self, image):
        return image.resize((self.w, self.h))


class SharpnessOperation(BaseOperation):
    def __init__(self, factor):
        self.factor = float(factor)

    def apply(self, image):
        return ImageEnhance.Sharpness(image).enhance(self.factor)


class SaturationOperation(BaseOperation):
    def __init__(self, factor):
        self.factor = float(factor)

    def apply(self, image):
        return ImageEnhance.Color(image).enhance(self.factor)


class BlurOperation(BaseOperation):
    def __init__(self, radius):
        self.radius = float(radius)

    def apply(self, image):
        return image.filter(ImageFilter.GaussianBlur(self.radius))


class HueOperation(BaseOperation):
    def __init__(self, shift):
        self.shift = float(shift)

    def apply(self, image):
        img = image.convert("RGB")
        px = img.load()
        w, h = img.size
        shift = self.shift / 360.0

        for y in range(h):
            for x in range(w):
                r, g, b = px[x, y]
                h_, s, v = colorsys.rgb_to_hsv(r/255, g/255, b/255)
                h_ = (h_ + shift) % 1.0
                r2, g2, b2 = colorsys.hsv_to_rgb(h_, s, v)
                px[x, y] = (int(r2*255), int(g2*255), int(b2*255))
        return img


class SketchOperation(BaseOperation):
    def apply(self, image):
        gray = image.convert("L")
        blurred = gray.filter(ImageFilter.GaussianBlur(5))
        return Image.blend(gray, blurred, 0.5).convert("RGB")


class VignetteOperation(BaseOperation):
    def apply(self, image):
        img = image.copy()
        px = img.load()
        w, h = img.size
        for y in range(h):
            for x in range(w):
                dx = (x - w/2) / (w/2)
                dy = (y - h/2) / (h/2)
                d = dx*dx + dy*dy
                fade = max(0, 1 - d)
                r, g, b = px[x, y]
                px[x, y] = (int(r*fade), int(g*fade), int(b*fade))
        return img


class AddTextOperation(BaseOperation):
    def __init__(self, text, x, y, size, color):
        self.text = text
        self.x = int(x)
        self.y = int(y)
        self.size = int(size)
        self.color = color

    def apply(self, image):
        img = image.copy()
        draw = ImageDraw.Draw(img)
        try:
            font = ImageFont.truetype("arial.ttf", self.size)
        except Exception:
            font = ImageFont.load_default()
        draw.text((self.x, self.y), self.text, fill=self.color, font=font)
        return img
