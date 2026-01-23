# Evolution Stables Asset Library Automation

Automated system for generating, organizing, and tracking racing content assets.

## Features
- **Automated Generation**: Orchestrates image generation via local ComfyUI or Mock mode.
- **Auto-Organization**: Sorts assets into category folders based on prompts.
- **Metadata Management**: Generates JSON metadata for every asset for easy search and indexing.
- **Tracking**: Updates status and details in a central CSV (syncable to Google Sheets).
- **Searchable**: Includes a helper script to find assets by tags, categories, or content.

## Project Structure
- `generate.py`: Main orchestration script.
- `asset-library-prompts.csv`: Source of truth for prompts and status tracking.
- `asset-library/`: Output directory for generated assets and metadata.
- `helpers/search.py`: Utility for searching the library.
- `helpers/gsync.py`: Template for Google Sheets synchronization.
- `requirements.txt`: Python dependencies.

## Setup
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. (Optional) Configure ComfyUI:
   Ensure your ComfyUI instance is running (default: `127.0.0.1:8188`).

## Usage

### Generate Assets
To run the generation process (using Mock mode by default):
```bash
python generate.py --mode mock
```

To use ComfyUI (prototype):
```bash
python generate.py --mode comfyui
```

### Search Assets
```bash
python helpers/search.py "thoroughbred"
```

### Sync to Google Sheets
1. Place your `service_account.json` in the root of the project.
2. Run:
```bash
python helpers/gsync.py --sheet "Evolution Stables Asset Library"
```

## Asset Metadata Format
Each asset includes a `.json` file with:
- ID
- Filename (relative)
- Prompt
- Category
- Shot Type
- Tags
- Created Date
- Generation ID

## V1.0 Notes
- Built for "Working > Perfect".
- Currently supports local CSV tracking which can be easily imported to Google Sheets.
- ComfyUI integration is a prototype structure; customize the `ComfyUIGenerator` class in `generate.py` with your specific workflows.
