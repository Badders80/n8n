import os
import json
import time
import requests
import logging
from ..base import BaseGenerator

logger = logging.getLogger(__name__)

class ComfyUIGenerator(BaseGenerator):
    def __init__(self, config=None):
        super().__init__(config)
        self.endpoint = self.config.get('endpoint', 'http://localhost:8188')
        self.model = self.config.get('model', 'flux-schnell')
        self.timeout = self.config.get('timeout', 120)
        self.settings = self.config.get('settings', {
            'width': 1024,
            'height': 1024,
            'steps': 4,
            'guidance_scale': 1.0
        })

    def generate(self, prompt: str, output_path: str, params: dict = None) -> dict:
        start_time = time.time()
        logger.info(f"Generating via ComfyUI at {self.endpoint} using {self.model}")

        # Basic workflow structure - this is a simplified placeholder
        # In a real scenario, this would be a complete API-formatted JSON
        workflow = self._get_workflow(prompt, params)

        try:
            # 1. Queue prompt
            response = requests.post(f"{self.endpoint}/prompt", json={"prompt": workflow})
            response.raise_for_status()
            prompt_id = response.json().get('prompt_id')
            logger.info(f"Queued prompt ID: {prompt_id}")

            # 2. Poll for completion
            completed = False
            elapsed = 0
            while not completed and elapsed < self.timeout:
                hist_resp = requests.get(f"{self.endpoint}/history/{prompt_id}")
                hist_resp.raise_for_status()
                history = hist_resp.json()

                if prompt_id in history:
                    completed = True
                    break

                time.sleep(2)
                elapsed = time.time() - start_time

            if not completed:
                raise TimeoutError(f"ComfyUI generation timed out after {self.timeout}s")

            # 3. Get image filename from history
            outputs = history[prompt_id].get('outputs', {})
            # This logic depends on the specific workflow node that saves the image
            image_filename = None
            for node_id in outputs:
                if 'images' in outputs[node_id]:
                    image_filename = outputs[node_id]['images'][0]['filename']
                    break

            if not image_filename:
                raise ValueError("No image output found in ComfyUI history")

            # 4. Download result
            view_resp = requests.get(f"{self.endpoint}/view", params={"filename": image_filename})
            view_resp.raise_for_status()

            with open(output_path, 'wb') as f:
                f.write(view_resp.content)

            return {
                'image_data': output_path,
                'generation_id': prompt_id,
                'metadata': {
                    'model': self.model,
                    'generation_time': time.time() - start_time,
                    'provider': 'comfyui-local',
                    'comfy_image': image_filename
                }
            }

        except Exception as e:
            logger.error(f"ComfyUI generation failed: {e}")
            raise

    def validate_config(self) -> bool:
        return bool(self.endpoint)

    def health_check(self) -> bool:
        try:
            resp = requests.get(f"{self.endpoint}/system_stats", timeout=5)
            return resp.status_code == 200
        except:
            return False

    def _get_workflow(self, prompt, params):
        # This is a dummy workflow JSON structure
        # In practice, AB should provide a valid API JSON export from ComfyUI
        return {
            "3": {
                "inputs": {
                    "seed": int(time.time()),
                    "steps": self.settings.get('steps', 4),
                    "cfg": self.settings.get('guidance_scale', 1.0),
                    "sampler_name": "euler",
                    "scheduler": "simple",
                    "denoise": 1,
                    "model": ["4", 0],
                    "positive": ["6", 0],
                    "negative": ["7", 0],
                    "latent_image": ["5", 0]
                },
                "class_type": "KSampler"
            },
            "6": {
                "inputs": {
                    "text": prompt,
                    "clip": ["4", 1]
                },
                "class_type": "CLIPTextEncode"
            },
            # ... and so on for a full Flux workflow
        }
