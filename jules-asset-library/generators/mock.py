import os
import logging
from PIL import Image, ImageDraw
from .base import BaseGenerator

logger = logging.getLogger(__name__)

class MockGenerator(BaseGenerator):
    def generate(self, prompt: str, output_path: str, params: dict = None) -> dict:
        logger.info(f"Mock generating image for prompt: {prompt[:50]}...")

        # Create a simple image with text
        img = Image.new('RGB', (1024, 1024), color=(73, 109, 137))
        d = ImageDraw.Draw(img)
        d.text((10, 10), f"Mock Image\nPrompt: {prompt[:100]}...", fill=(255, 255, 0))
        img.save(output_path)

        logger.info(f"Saved mock image to {output_path}")

        return {
            'image_data': output_path,
            'generation_id': 'mock-gen-id',
            'metadata': {
                'model': 'mock-model',
                'provider': 'mock',
                'status': 'success'
            }
        }

    def validate_config(self) -> bool:
        return True

    def health_check(self) -> bool:
        return True
