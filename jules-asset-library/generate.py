import os
import pandas as pd
import json
import yaml
import shutil
import logging
import argparse
from datetime import datetime

# Import modular generators
from generators.mock import MockGenerator
from generators.local.comfyui import ComfyUIGenerator
from generators.api.replicate import ReplicateGenerator
from generators.api.runway import RunwayGenerator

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

    def save_metadata(self, asset_data, gen_metadata=None):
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
            "status": "completed",
            "generation_metadata": gen_metadata or {}
        }

        metadata_filename = f"{padded_id}_metadata.json"
        metadata_path = os.path.join(self.output_dir, category, metadata_filename)

        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)

        logger.info(f"Saved metadata for asset {asset_id} to {metadata_path}")
        return rel_path

def load_config(config_path):
    if not os.path.exists(config_path):
        # Create from templates
        base_dir = os.path.dirname(os.path.abspath(__file__))
        local_tmpl = os.path.join(base_dir, "generators/local/config.template.yaml")
        api_tmpl = os.path.join(base_dir, "generators/api/config.template.yaml")

        full_config = {}
        if os.path.exists(local_tmpl):
            with open(local_tmpl, 'r') as f:
                full_config.update(yaml.safe_load(f))
        if os.path.exists(api_tmpl):
            with open(api_tmpl, 'r') as f:
                full_config.update(yaml.safe_load(f))

        with open(config_path, 'w') as f:
            yaml.dump(full_config, f)
        logger.info(f"Created new config.yaml from templates at {config_path}")
        return full_config

    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

def get_generator(mode, provider, config):
    if mode == 'mock':
        return MockGenerator()

    if mode == 'local':
        if provider == 'comfyui':
            return ComfyUIGenerator(config.get('comfyui', {}))

    if mode == 'api':
        if provider == 'replicate':
            return ReplicateGenerator(config.get('replicate', {}))
        if provider == 'runway':
            return RunwayGenerator(config.get('runway', {}))

    raise ValueError(f"Unsupported mode/provider: {mode}/{provider}")

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))

    parser = argparse.ArgumentParser(description="Evolution Stables Asset Library Generator")
    parser.add_argument("--mode", choices=["mock", "local", "api"], default="mock", help="Generation mode")
    parser.add_argument("--provider", choices=["comfyui", "replicate", "runway"], help="Generator provider")
    parser.add_argument("--model", help="Model to use (overrides config)")
    parser.add_argument("--csv", default=os.path.join(base_dir, "asset-library-prompts.csv"), help="Path to prompts CSV")
    parser.add_argument("--output", default=os.path.join(base_dir, "asset-library"), help="Output directory")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of assets to generate")
    parser.add_argument("--dry-run", action="store_true", help="Validate setup without generating")

    args = parser.parse_args()

    # 1. Load Config
    config_path = os.path.join(base_dir, "config.yaml")
    config = load_config(config_path)

    # 2. Get Generator
    try:
        generator = get_generator(args.mode, args.provider, config)
    except ValueError as e:
        logger.error(e)
        return

    # 3. Validate and Health Check
    if not generator.validate_config():
        logger.error(f"Configuration validation failed for {args.mode}/{args.provider}")
        return

    if not generator.health_check():
        logger.warning(f"Health check failed for {args.mode}/{args.provider}. Make sure the service is running.")
        if args.mode != 'mock' and not args.dry_run:
             logger.error("Aborting due to failed health check.")
             return

    if args.dry_run:
        logger.info("Dry run complete. Setup looks good!")
        return

    # 4. Process Prompts
    am = AssetManager(args.csv, args.output)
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

        category_dir = am.ensure_category_dir(category)
        am.update_status(asset_id, 'processing')

        padded_id = f"{int(asset_id):03d}"
        image_filename = f"{padded_id}_{shot_type}.jpg"
        image_path = os.path.join(category_dir, image_filename)

        try:
            params = {}
            if args.model:
                params['model'] = args.model

            result = generator.generate(prompt, image_path, params)

            gen_id = result.get('generation_id')
            gen_metadata = result.get('metadata', {})

            rel_path = am.save_metadata({**row.to_dict(), 'Generation_ID': gen_id}, gen_metadata)
            am.update_status(asset_id, 'completed', asset_url=rel_path, generation_id=gen_id)

        except Exception as e:
            logger.error(f"Failed to generate asset {asset_id}: {e}")
            am.update_status(asset_id, 'failed', notes=str(e))

if __name__ == "__main__":
    main()
