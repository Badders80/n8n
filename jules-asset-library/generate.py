import os
import pandas as pd
import json
from datetime import datetime
import logging
from abc import ABC, abstractmethod
import requests
from PIL import Image, ImageDraw, ImageFont
import time

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class AssetManager:
    def __init__(self, csv_path, output_dir):
        self.csv_path = csv_path
        self.output_dir = output_dir
        self.df = None
        self.load_prompts()

    def load_prompts(self):
        if os.path.exists(self.csv_path):
            self.df = pd.read_csv(self.csv_path)
            logger.info(f"Loaded {len(self.df)} prompts from {self.csv_path}")
        else:
            logger.error(f"CSV file not found at {self.csv_path}")
            raise FileNotFoundError(f"CSV file not found at {self.csv_path}")

    def ensure_category_dir(self, category):
        category_path = os.path.join(self.output_dir, category)
        if not os.path.exists(category_path):
            os.makedirs(category_path)
            logger.info(f"Created category directory: {category_path}")
        return category_path

    def update_status(self, asset_id, status, asset_url=None, generation_id=None, notes=None):
        idx = self.df[self.df['ID'] == asset_id].index
        if not idx.empty:
            self.df.at[idx[0], 'Status'] = status
            if asset_url:
                self.df.at[idx[0], 'Asset_URL'] = asset_url
            if generation_id:
                self.df.at[idx[0], 'Generation_ID'] = generation_id
            if notes:
                self.df.at[idx[0], 'Notes'] = notes

            if 'Created_Date' not in self.df.columns or pd.isna(self.df.at[idx[0], 'Created_Date']):
                 self.df.at[idx[0], 'Created_Date'] = datetime.now().isoformat()

            self.save_csv()
        else:
            logger.warning(f"Asset ID {asset_id} not found in CSV.")

    def save_csv(self):
        self.df.to_csv(self.csv_path, index=False)
        logger.info(f"Saved tracking info to {self.csv_path}")

    def save_metadata(self, asset_data):
        category = asset_data['Category']
        asset_id = asset_data['ID']
        shot_type = asset_data['Shot_Type']

        # Zero-pad ID
        padded_id = f"{int(asset_id):03d}"
        filename = f"{padded_id}_{shot_type}.jpg"
        rel_path = os.path.join(category, filename)

        metadata = {
            "id": int(asset_id),
            "filename": rel_path,
            "prompt": asset_data['Prompt'],
            "category": category,
            "shot_type": shot_type,
            "tags": [tag.strip() for tag in asset_data['Tags'].split(',')] if isinstance(asset_data['Tags'], str) else [],
            "asset_type": asset_data['Asset_Type'],
            "created_date": datetime.now().isoformat(),
            "generation_id": asset_data.get('Generation_ID', ""),
            "status": "completed"
        }

        metadata_filename = f"{padded_id}_metadata.json"
        metadata_path = os.path.join(self.output_dir, category, metadata_filename)

        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)

        logger.info(f"Saved metadata for asset {asset_id} to {metadata_path}")
        return rel_path

class ImageGenerator(ABC):
    @abstractmethod
    def generate(self, prompt, output_path):
        pass

class MockGenerator(ImageGenerator):
    def generate(self, prompt, output_path):
        logger.info(f"Mock generating image for prompt: {prompt[:50]}...")
        # Create a simple image with text
        img = Image.new('RGB', (1024, 1024), color=(73, 109, 137))
        d = ImageDraw.Draw(img)
        d.text((10, 10), f"Mock Image\nPrompt: {prompt[:100]}...", fill=(255, 255, 0))
        img.save(output_path)
        logger.info(f"Saved mock image to {output_path}")
        return "mock-gen-id"

class ComfyUIGenerator(ImageGenerator):
    def __init__(self, server_address="127.0.0.1:8188", workflow_path=None):
        self.server_address = server_address
        self.workflow_path = workflow_path

    def generate(self, prompt, output_path):
        logger.info(f"Connecting to ComfyUI at {self.server_address}...")

        # V1.0 Implementation Plan for AB:
        # 1. Load a workflow JSON (exported from ComfyUI)
        # 2. Find the node with the prompt (usually a CLIPTextEncode or similar)
        # 3. Replace the text with `prompt`
        # 4. Send to http://{server_address}/prompt

        # Example Workflow interaction structure:
        # workflow = json.load(open(self.workflow_path)) if self.workflow_path else {}
        # workflow["6"]["inputs"]["text"] = prompt  # Example node ID

        logger.warning("ComfyUI generation requires a workflow.json to be fully functional.")
        logger.info("Falling back to Mock for this demonstration.")

        mock = MockGenerator()
        return mock.generate(prompt, output_path)

def main():
    import argparse
    # Get the directory where the script is located
    base_dir = os.path.dirname(os.path.abspath(__file__))

    parser = argparse.ArgumentParser(description="Evolution Stables Asset Library Generator")
    parser.add_argument("--mode", choices=["mock", "comfyui"], default="mock", help="Generation mode")
    parser.add_argument("--csv", default=os.path.join(base_dir, "asset-library-prompts.csv"), help="Path to prompts CSV")
    parser.add_argument("--output", default=os.path.join(base_dir, "asset-library"), help="Output directory")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of assets to generate")

    args = parser.parse_args()

    am = AssetManager(args.csv, args.output)

    if args.mode == "mock":
        generator = MockGenerator()
    else:
        generator = ComfyUIGenerator()

    pending_assets = am.df[am.df['Status'] == 'pending']
    if args.limit:
        pending_assets = pending_assets.head(args.limit)

    logger.info(f"Found {len(pending_assets)} pending assets to generate.")

    for _, row in pending_assets.iterrows():
        asset_id = row['ID']
        prompt = row['Prompt']
        category = row['Category']
        shot_type = row['Shot_Type']

        logger.info(f"Processing Asset {asset_id} [{category}]")

        # 1. Ensure directory
        category_dir = am.ensure_category_dir(category)

        # 2. Update status to processing
        am.update_status(asset_id, 'processing')

        # 3. Generate image
        padded_id = f"{int(asset_id):03d}"
        image_filename = f"{padded_id}_{shot_type}.jpg"
        image_path = os.path.join(category_dir, image_filename)

        try:
            gen_id = generator.generate(prompt, image_path)

            # 4. Save metadata
            rel_path = am.save_metadata({**row.to_dict(), 'Generation_ID': gen_id})

            # 5. Update status to completed
            am.update_status(asset_id, 'completed', asset_url=rel_path, generation_id=gen_id)

        except Exception as e:
            logger.error(f"Failed to generate asset {asset_id}: {e}")
            am.update_status(asset_id, 'failed', notes=str(e))

if __name__ == "__main__":
    main()
