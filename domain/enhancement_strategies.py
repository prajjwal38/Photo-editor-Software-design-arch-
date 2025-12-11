# domain/enhancement_strategies.py
from PIL import ImageOps, ImageEnhance

class AIEnhancementStrategy:
    def enhance(self, image):
        # Placeholder for real AI enhancement
        enhancer = ImageEnhance.Sharpness(image)
        return enhancer.enhance(1.5)


class FallbackEnhancementStrategy:
    def enhance(self, image):
        return ImageOps.autocontrast(image.convert("RGB"))
