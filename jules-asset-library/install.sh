#!/bin/bash
# Evolution Asset Library - Local Setup

echo "🎬 Setting up Evolution Asset Library..."

# 1. Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3."
    exit 1
fi

# 2. Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi
source venv/bin/activate

# 3. Install dependencies
echo "🛠️ Installing dependencies..."
pip install -r requirements.txt

# 4. Check ComfyUI availability
echo "🔍 Checking for ComfyUI..."
if curl -s http://localhost:8188/system_stats &> /dev/null; then
    echo "✅ ComfyUI detected at http://localhost:8188"
else
    echo "⚠️  ComfyUI not detected - start it before generating locally"
fi

# 5. Create config from template
if [ ! -f "config.yaml" ]; then
    echo "📝 Creating config.yaml from templates..."
    # generate.py handles this if it doesn't exist, but we can do it here too
    python3 generate.py --dry-run --mode mock
    echo "✅ Created config.yaml - review and adjust if needed"
fi

# 6. Test mock generation
echo "🧪 Testing pipeline with mock..."
python3 generate.py --mode mock --limit 3

# 7. Success
echo ""
echo "✅ Setup complete!"
echo ""
echo "NEXT STEPS:"
echo "1. Make sure ComfyUI is running (http://localhost:8188)"
echo "2. Review config.yaml if needed"
echo "3. Test local: python generate.py --mode local --provider comfyui --limit 1"
echo "4. Full run:  python generate.py --mode local --provider comfyui"
