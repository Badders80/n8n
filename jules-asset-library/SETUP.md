# Local Setup Guide

This guide explains how to set up the Evolution Stables Asset Library for local GPU generation using ComfyUI.

## Prerequisites
- **Python 3.10+**
- **ComfyUI** installed and running on your local machine or WSL2.
- **Flux Models** (Schnell or Dev) loaded in ComfyUI.

## Quick Install
Run the automated installation script:
```bash
./install.sh
```

## Manual Setup
1. **Virtual Environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/WSL
   # or
   .\venv\Scripts\activate  # Windows
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure**:
   The first time you run `generate.py`, it will create a `config.yaml`.
   Edit `config.yaml` to match your ComfyUI setup:
   ```yaml
   comfyui:
     endpoint: http://localhost:8188
     model: flux-schnell
     settings:
       steps: 4
       width: 1024
       height: 1024
   ```

## Running the System

### 1. Test Mock Mode
Always a good idea to ensure the tracking and folder logic works first:
```bash
python generate.py --mode mock --limit 3
```

### 2. Run Local GPU Generation
Make sure ComfyUI is running, then:
```bash
python generate.py --mode local --provider comfyui
```

### 3. Using Different Models
```bash
python generate.py --mode local --provider comfyui --model flux-dev
```

## Troubleshooting
- **ComfyUI Connection**: Ensure you can access `http://localhost:8188` in your browser. If using WSL2, you might need to use the actual IP of your Windows host if `localhost` doesn't resolve.
- **Memory Errors**: Flux models require significant VRAM (12GB+ recommended). If you get OOM errors, try using the `flux-schnell` model which is more efficient.
