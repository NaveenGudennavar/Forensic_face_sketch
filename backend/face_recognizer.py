import os
import shutil
from typing import List, Dict, Tuple, Optional
from deepface import DeepFace
import pandas as pd

# Define paths
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
IMAGES_DB_DIR = os.path.join(DATA_DIR, 'images')
SKETCHES_DIR = os.path.join(DATA_DIR, 'sketches')

class FaceRecognizer:
    def __init__(self):
        self.ensure_directories()
        
    def ensure_directories(self):
        os.makedirs(IMAGES_DB_DIR, exist_ok=True)
        os.makedirs(SKETCHES_DIR, exist_ok=True)
        
    def save_sketch(self, source_path: str) -> str:
        """Saves a sketch to the sketches directory"""
        filename = os.path.basename(source_path)
        target_path = os.path.join(SKETCHES_DIR, filename)
        shutil.copy2(source_path, target_path)
        return target_path

    def find_matches(self, img_path: str, model_name: str = "Facenet512", threshold: float = 0.4) -> List[Dict]:
        """
        Finds faces in the database that match the input image.
        
        Args:
            img_path: Path to the sketch/photo to search for
            model_name: DeepFace model to use (Facenet512, ArcFace, VGG-Face)
            threshold: Distance threshold for matching (higher = more lenient)
                      - Facenet512: 0.3-0.4 (strict), 0.5-0.7 (moderate), 0.8-1.0 (lenient)
                      - ArcFace: 0.4-0.5 (strict), 0.6-0.7 (moderate), 0.8-1.0 (lenient)
        
        Returns:
            List of dictionaries with 'identity', 'distance', 'similarity'.
        """
        try:
            # Check if there are images in the DB directory
            if not os.listdir(IMAGES_DB_DIR):
                print("DEBUG: Database directory is empty.")
                return []

            print(f"DEBUG: Starting recognition with model {model_name}, threshold {threshold}...")
            
            # DeepFace.find returns a list of dataframes
            results = DeepFace.find(
                img_path=img_path,
                db_path=IMAGES_DB_DIR,
                model_name=model_name,
                detector_backend="opencv", 
                distance_metric="cosine",
                enforce_detection=False,
                threshold=threshold,  # INCREASED THRESHOLD for more matches
                silent=False # Enable logs from DeepFace
            )
            
            matches = []
            if results and len(results) > 0:
                df = results[0]
                if not df.empty:
                    print("DEBUG: Matches found inside DeepFace dataframe:")
                    print(df)
                    
                    # Convert dataframe to list of dicts
                    for index, row in df.iterrows():
                        identity = row['identity']
                        distance = row['distance'] 
                        
                        # Calculate similarity percentage
                        # Lower distance = higher similarity
                        # For cosine: distance is between 0 and 2 (0=identical, 2=opposite)
                        sim_raw = (1 - distance)
                        similarity = max(0, min(100, sim_raw * 100))
                        
                        # Extract name from filename
                        filename = os.path.basename(identity)
                        name = os.path.splitext(filename)[0]
                        
                        matches.append({
                            "identity": identity,
                            "filename": filename,
                            "name": name,
                            "id": name, 
                            "distance": distance,
                            "similarity": similarity
                        })
                        
                    # Sort by best match (lowest distance) first
                    matches = sorted(matches, key=lambda x: x['distance'])
                else:
                    print(f"DEBUG: DeepFace returned empty dataframe (no matches below threshold {threshold}).")
            else:
                print("DEBUG: DeepFace returned no results.")
                        
            return matches
            
        except Exception as e:
            print(f"Error in face recognition: {e}")
            import traceback
            traceback.print_exc()
            return []

    def add_person_image(self, img_path: str, name: str):
        """Adds a person's image to the database"""
        # Create a safe filename
        ext = os.path.splitext(img_path)[1]
        safe_name = "".join([c for c in name if c.isalpha() or c.isdigit() or c==' ']).rstrip()
        filename = f"{safe_name}{ext}"
        target_path = os.path.join(IMAGES_DB_DIR, filename)
        shutil.copy2(img_path, target_path)
        
        # Trigger representation regeneration by removing cache files
        # DeepFace creates .pkl files for each model
        for pkl_file in ["representations_arcface.pkl", "representations_facenet512.pkl", "representations_vgg_face.pkl"]:
            pkl_path = os.path.join(IMAGES_DB_DIR, pkl_file)
            if os.path.exists(pkl_path):
                os.remove(pkl_path)
                print(f"DEBUG: Removed {pkl_file} to force re-indexing")
