import os
import json
import argparse

def search_assets(base_dir, query, category=None):
    results = []
    for root, dirs, files in os.walk(base_dir):
        for file in files:
            if file.endswith("_metadata.json"):
                path = os.path.join(root, file)
                with open(path, 'r') as f:
                    metadata = json.load(f)

                # Filter by category if specified
                if category and metadata.get('category') != category:
                    continue

                # Search in prompt, tags, or shot_type
                query = query.lower()
                prompt = metadata.get('prompt', '').lower()
                tags = [t.lower() for t in metadata.get('tags', [])]
                shot_type = metadata.get('shot_type', '').lower()

                if query in prompt or query in shot_type or any(query in tag for tag in tags):
                    results.append(metadata)

    return results

def main():
    parser = argparse.ArgumentParser(description="Search Evolution Stables Asset Library")

    # Get the directory where the script is located
    base_dir = os.path.dirname(os.path.abspath(__file__))
    default_asset_dir = os.path.join(os.path.dirname(base_dir), "asset-library")

    parser.add_argument("query", help="Search query (tags, prompt, or shot type)")
    parser.add_argument("--category", help="Filter by category")
    parser.add_argument("--dir", default=default_asset_dir, help="Asset library directory")

    args = parser.parse_args()

    results = search_assets(args.dir, args.query, args.category)

    if not results:
        print(f"No assets found for query: '{args.query}'")
    else:
        print(f"Found {len(results)} assets:")
        for res in results:
            print(f"- [{res['category']}] {res['filename']} (ID: {res['id']})")
            print(f"  Tags: {', '.join(res['tags'])}")
            print(f"  Prompt: {res['prompt'][:100]}...")
            print("-" * 40)

if __name__ == "__main__":
    main()
