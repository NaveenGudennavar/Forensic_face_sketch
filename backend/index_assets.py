import os
import json

# Corrected path based on where we copied to
base_path = r"c:\MINOR-PROJECT\Forensic1\WEB-FORENSIC\assets\elements\sketch elements"
output_file = r"c:\MINOR-PROJECT\Forensic1\WEB-FORENSIC\backend\nlp_assets_config.json"

categories = [
    "head", "eyes", "eyebrows", "nose", "lips", "hair", "ears", "facialHair", "glasses", "mustach"
]

config = {}

def scan_dir(path):
    files = []
    if not os.path.exists(path):
        return files
    for f in os.listdir(path):
        if f.lower().endswith(('.png', '.jpg', '.jpeg')):
             # RELATIVE path for web: assets/elements/sketch elements/...
             # We want the path starting after 'WEB-FORENSIC'
             full_path = os.path.join(path, f)
             rel_path = os.path.relpath(full_path, r"c:\MINOR-PROJECT\Forensic1\WEB-FORENSIC")
             # Use forward slashes
             rel_path = rel_path.replace("\\", "/")
             files.append(rel_path)
    return sorted(files)

for cat in categories:
    # Handle mappings if folder names differ
    folder_name = cat
    if cat == "facialHair":
        folder_name = "mustach" 
    
    cat_path = os.path.join(base_path, folder_name)
    
    if cat == "eyes": # Eyes have sub-folders for gender
        man_path = os.path.join(cat_path, "man")
        woman_path = os.path.join(cat_path, "woman")
        config["eyes"] = {
            "man": scan_dir(man_path),
            "woman": scan_dir(woman_path)
        }
    else:
        config[cat] = scan_dir(cat_path)

print("Indexing complete...")
with open(output_file, 'w') as f:
    json.dump(config, f, indent=4)
print(f"Config saved to {output_file}")
