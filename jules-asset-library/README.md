# Evolution Stables Asset Library Automation

Automated system for generating, organizing, and tracking racing content assets. Now featuring a modular architecture for local GPU and API generation.

## 🚀 New in v1.1: Modular Architecture
- **Local GPU Support**: Direct integration with ComfyUI for zero-cost generation on your RTX 3060.
- **Pluggable Generators**: Easily switch between Mock, ComfyUI, Replicate, and Runway.
- **Config Management**: Centralized `config.yaml` for all provider settings.
- **One-Command Setup**: New `install.sh` for rapid deployment.

## Project Structure
- `generate.py`: Main orchestration script.
- `generators/`: Pluggable generator modules (Mock, ComfyUI, API Stubs).
- `asset-library-prompts.csv`: Source of truth for prompts and status.
- `asset-library/`: Output directory for assets and metadata.
- `helpers/`: Utility scripts (Search, GSheets Sync).
- `install.sh`: Automated setup script.

## Quick Start
1. **Setup**:
   ```bash
   chmod +x install.sh
   ./install.sh
   ```
2. **Generate Locally (ComfyUI)**:
   ```bash
   python generate.py --mode local --provider comfyui
   ```
3. **Generate via Mock (Testing)**:
   ```bash
   python generate.py --mode mock
   ```

## Documentation
- [SETUP.md](SETUP.md): Detailed local installation and configuration guide.
- [README_v1.md](README_v1.md): Original v1.0 documentation.

## Asset Metadata
Each asset includes a `.json` file with:
- Standard prompt and category data.
- **Generation Metadata**: Specific details from the generator (e.g., model used, generation time, provider).

## v1.1 Notes
- **ComfyUI**: Optimized for Flux Schnell (4 steps) on local hardware.
- **API Stubs**: Replicate and Runway stubs are ready for implementation once API keys are available.
