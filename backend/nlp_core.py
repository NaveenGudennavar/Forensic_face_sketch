import spacy
import os
import json
import subprocess
import sys

class OfflineNLPProcessor:
    def __init__(self):
        self.nlp = None
        self.load_model()
        
        # Feature mapping dictionaries (synonyms to standard values)
        self.synonyms = {
            # Eyes
            "tiny": "small", "little": "small", "beady": "small",
            "huge": "large", "big": "large", "wide": "large",
            "circular": "round",
            "average": "medium",
            # "almond", "narrow" are already valid keywords
            
            # Nose
            "sharp": "pointed", "pointy": "pointed",
            "broad": "wide", "fat": "wide",
            "thin": "narrow", "skinny": "narrow",
            "average": "medium",
            
            # Lips
            "thick": "full", "plump": "full",
            "skinny": "thin",
            "large": "big",
            
            # Hair
            "balding": "bald", "shaved": "bald", "buzzcut": "short", "buzz": "short",
            "flowing": "long", "shoulder": "medium",
            "crop": "short", "cropped": "short",
            "kinky": "curly", "coiled": "curly", "frizzy": "curly",
            # Keep these as-is (they match asset filenames directly)
            # "bald", "curly", "medium", "short", "straight", "wavy" are already valid
            
            # Eyebrows
            "bushy": "thick", "heavy": "thick",
            "pencil": "thin",
            "curved": "arched", "raised": "arched",
            "flat": "straight",
            # Keep these as-is (they match asset filenames directly)
            # "arched", "normal", "straight", "thick" are already valid
            
            # Head
            "circular": "round",
            "elongated": "long",
            "jaw": "square", "blocky": "square",
            "large": "big"
        }
        
        # Load available assets from config
        self.assets_config = {}
        self.assets_config_path = os.path.join(os.path.dirname(__file__), 'nlp_assets_config.json')
        self.load_assets_config()
        
    def load_assets_config(self):
        try:
            if os.path.exists(self.assets_config_path):
                with open(self.assets_config_path, 'r') as f:
                    self.assets_config = json.load(f)
                print(f"Loaded {len(self.assets_config)} asset categories.")
            else:
                print("Warning: nlp_assets_config.json not found.")
        except Exception as e:
            print(f"Error loading asset config: {e}")

    def load_model(self):
        """Load spaCy model, downloading if necessary."""
        model_name = "en_core_web_sm"
        try:
            self.nlp = spacy.load(model_name)
            print(f"Loaded existing spaCy model: {model_name}")
        except OSError:
            print(f"Model {model_name} not found. Downloading...")
            try:
                subprocess.check_call([sys.executable, "-m", "spacy", "download", model_name])
                self.nlp = spacy.load(model_name)
                print(f"Successfully downloaded and loaded {model_name}")
            except Exception as e:
                print(f"Failed to download spaCy model: {e}")
                # Fallback or error handling could go here
                
    def normalize_feature(self, value):
        """Convert synonyms to standard values."""
        if not value:
            return ""
        value = value.lower().strip()
        return self.synonyms.get(value, value)

    def process_description(self, text):
        """
        Process witness description and extract facial features.
        Returns features dict AND processing steps for visualization.
        """
        if not self.nlp:
            # Return an error and empty steps if NLP model is not loaded
            return {"error": "NLP model not loaded"}, {
                'original': text,
                'tokens': [],
                'filtered_tokens': [],
                'entities': []
            }
            
        doc = self.nlp(text)
        
        # Track processing steps for animation
        steps = {
            'original': text,
            'tokens': [],
            'filtered_tokens': [],
            'entities': []
        }
        
        features = {
            "gender_age": "",
            "head_shape": "",
            "hair_style": "",
            "eye_type": "",
            "eyebrow_type": "",
            "nose_type": "",
            "lip_type": "",
            "facial_hair": "none"
        }
        
        # Step 1: Tokenization
        steps['tokens'] = [token.text for token in doc]
        
        # Step 2: Stop word removal & filtering
        # Use spaCy's built-in stop word detection as requested
        steps['filtered_tokens'] = [token.text for token in doc if not token.is_stop and not token.is_punct and not token.is_space]
        
        # Step 3: Entity extraction
        for ent in doc.ents:
            steps['entities'].append({'text': ent.text, 'label': ent.label_})
        
        # Keywords for direct matching (Added 'women')
        genders = ["man", "male", "boy", "woman", "women", "female", "girl", "guy", "lady", "she", "her", "he", "him"]
        head_shapes = ["round", "oval", "square", "heart", "diamond", "long", "wide", "big", "small", "default"]
        hair_styles = ["short", "long", "curly", "bald", "wavy", "straight", "spiky", "medium"]
        nose_types = ["flat", "large", "medium", "narrow", "pointed", "small", "wide"]
        lip_types = ["big", "full", "medium", "thin", "wide"]
        eye_types = ["almond", "large", "medium", "narrow", "round", "small"]
        
        # 1. Entity Extraction (Age, simple Gender)
        for ent in doc.ents:
            if ent.label_ == "DATE": # "30 years old" often caught as DATE
                if "year" in ent.text:
                    pass
            
        # 2. Rule-Based Extraction using POS tagging and dependency parsing
        gender_priority = 0 # 0=none, 1=pronoun, 2=noun

        # Blacklist for adjectives that are actually stopwords or unwanted
        blacklist_adj = {"to", "the", "a", "an", "this", "that", "my", "his", "her", "their", "frame", "framed", "combine", "soften"}

        for token in doc:
            token_lower = token.text.lower()
            
            # Check for direct gender keywords with PRIORITY
            if token_lower in genders:
                # Nouns (Priority 2)
                if token_lower in ["man", "male", "boy", "guy", "woman", "women", "female", "girl", "lady"]:
                    current_priority = 2
                    detected_gender = "man" if token_lower in ["man", "male", "boy", "guy"] else "woman"
                    
                    # Only update if priority is >= current
                    if current_priority >= gender_priority:
                        features["gender_age"] = detected_gender
                        gender_priority = current_priority
                
                # Pronouns (Priority 1)
                elif token_lower in ["he", "him", "his", "she", "her"]:
                     current_priority = 1
                     detected_gender = "man" if token_lower in ["he", "him", "his"] else "woman"
                     
                     # Only update if we haven't found a NOUN yet
                     if current_priority > gender_priority:
                         features["gender_age"] = detected_gender
                         gender_priority = current_priority

            # Check for direct keywords (standalone)
            if token_lower in head_shapes and not features.get("head_shape"):
                features["head_shape"] = token_lower
            if token_lower in hair_styles and not features.get("hair_style"):
                features["hair_style"] = token_lower
            if token_lower in nose_types and not features.get("nose_type"):
                features["nose_type"] = token_lower
            if token_lower in lip_types and not features.get("lip_type"):
                features["lip_type"] = token_lower
            if token_lower in eye_types and not features.get("eye_type"):
                features["eye_type"] = token_lower
                
            # Dependency parsing for ADJ + NOUN patterns (e.g., "narrow eyes", "square face")
            if token.dep_ == "amod" and token.head.pos_ == "NOUN":
                adj_lower = token.text.lower()
                noun_lower = token.head.text.lower()
                
                # Normalize the adjective using synonyms
                normalized_adj = self.normalize_feature(adj_lower)
                
                # SKIP if in blacklist
                if normalized_adj in blacklist_adj:
                    continue

                # Map to appropriate feature based on noun
                if noun_lower in ["eyes", "eye"]:
                    features["eye_type"] = normalized_adj
                elif noun_lower in ["nose"]:
                    features["nose_type"] = normalized_adj
                elif noun_lower in ["lips", "lip", "mouth"]:
                    features["lip_type"] = normalized_adj
                elif noun_lower in ["eyebrows", "eyebrow", "brows", "brow"]:
                    print(f"[DEBUG EYEBROW] Found: '{adj_lower}' + '{noun_lower}' -> normalized: '{normalized_adj}'")
                    features["eyebrow_type"] = normalized_adj
                elif noun_lower in ["hair"]:
                    # For hair, prefer the adjective over standalone keywords ONLY if not already set
                    if not features.get("hair_style"):
                        features["hair_style"] = normalized_adj
                elif noun_lower in ["face", "head"]:
                    features["head_shape"] = normalized_adj
        
        # 3. Facial Hair Logic
        text_lower = text.lower()
        if "beard" in text_lower:
            features["facial_hair"] = "beard"
        elif "mustache" in text_lower or "moustache" in text_lower:
            features["facial_hair"] = "mustache"
        elif "goatee" in text_lower:
            features["facial_hair"] = "goatee"

        # STRICT OVERRIDE: If gender is woman, REMOVE facial hair
        if features.get("gender_age") == "woman":
             features["facial_hair"] = "none"

        # Validation: Gender is mandatory
        if not features.get("gender_age"):
            return {"error": "Gender not specified. Please include 'man', 'woman', 'male', or 'female' in your description."}, steps

        return features, steps

    def get_component_ids(self, features):
        """
        Map extracted features to specific component file paths using dynamic filename matching.
        Searches in 'assets/nlp-face-element/{gender}/{category}/' for files matching the description.
        """
        components = {}
        
        gender = features.get("gender_age", "man")
        if gender not in ["man", "woman"]: 
            gender = "man"

        # Base directory for NLP assets
        base_asset_dir = os.path.join("assets", "nlp-face-element")

        def get_matching_file(category, feature_value, gender_ctx):
            # Special handling for splitted components like ears
            search_cat = category
            search_val = str(feature_value).lower().strip()
            
            if category == "left_ear":
                search_cat = "ears"
                search_val = "left" # Force search for "left"
            elif category == "right_ear":
                search_cat = "ears"
                search_val = "right" # Force search for "right"

            # 1. Define search directory: assets/nlp-face-element/{gender}/{category}/
            target_dir = os.path.join(base_asset_dir, gender_ctx, search_cat)
            
            # Check if directory exists
            if not os.path.exists(target_dir):
                return None
            
            # 2. List all files in directory
            try:
                files = os.listdir(target_dir)
                files = [f for f in files if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
                if not files:
                    return None
            except OSError:
                return None

            # 3. Find match based on feature value (if available)
            val = str(feature_value).lower().strip()
            matched_file = None
            
            # For ears, we MUST match "left" or "right" if requested
            if category in ["left_ear", "right_ear"]:
                 # Prefer file with "left" or "right" AND the feature value if possible
                 for f in files:
                     if search_val in f.lower():
                         matched_file = f
                         break
            
            elif val and val != "none" and val != "":
                # Search for file containing the keyword (e.g., "curly" in "man-curly hair.png")
                for f in files:
                    if val in f.lower():
                        matched_file = f
                        break
            
            # 4. Fallback: Return first file if no match or no feature specified
            if not matched_file:
                 # If facial hair is "none", strictly return None (don't fallback to a beard)
                if category == "facialHair" and (val == "none" or not val):
                    return None
                
                # Default: take the first file found
                matched_file = files[0]

            # 5. Return web-accessible path
            # IMPORTANT: path must utilize forward slashes for web
            return f"assets/nlp-face-element/{gender_ctx}/{search_cat}/{matched_file}"

        # Map all components
        # Note: "ears" and "neck" are not extracted but we need them, so we just ask for a default
        
        categories = ["head", "eyes", "nose", "lips", "eyebrows", "hair", "left_ear", "right_ear", "neck"]
        
        for cat in categories:
            # For hair, we might want to prioritize based on "hair_style"
            feat_val = ""
            if cat == "head": feat_val = features.get("head_shape", "")
            elif cat == "eyes": feat_val = features.get("eye_type", "")
            elif cat == "nose": feat_val = features.get("nose_type", "")
            elif cat == "lips": feat_val = features.get("lip_type", "")
            elif cat == "eyebrows": feat_val = features.get("eyebrow_type", "")
            elif cat == "hair": feat_val = features.get("hair_style", "")
            
            path = get_matching_file(cat, feat_val, gender)
            if path:
                components[cat] = path

        # Facial Hair (Men only, unless specifically requested for women?)
        if gender == "man":
            fh_val = features.get("facial_hair", "none")
            path = get_matching_file("facialHair", fh_val, gender)
            if path:
                components["facialHair"] = path

        return components
