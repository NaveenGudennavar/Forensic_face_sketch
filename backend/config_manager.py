import json
import os
from typing import Dict, List, Optional, Any

CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'element_config.json')

class ElementConfig:
    def __init__(self, file_path: str = "", x: float = 0.0, y: float = 0.0, width: float = 0.0, height: float = 0.0):
        self.file: str = file_path
        self.x: float = x
        self.y: float = y
        self.width: float = width
        self.height: float = height
        self.scale: float = 1.0
        self.rotation: float = 0.0

    def to_dict(self):
        return {
            "file": self.file,
            "x": self.x,
            "y": self.y,
            "width": self.width,
            "height": self.height,
            "scale": self.scale,
            "rotation": self.rotation
        }

    @classmethod
    def from_dict(cls, data: dict):
        config = cls()
        config.file = data.get("file", "")
        config.x = data.get("x", 0.0)
        config.y = data.get("y", 0.0)
        config.width = data.get("width", 0.0)
        config.height = data.get("height", 0.0)
        config.scale = data.get("scale", 1.0)
        config.rotation = data.get("rotation", 0.0)
        return config

class ElementConfigManager:
    def __init__(self):
        self.config: Dict[str, Any] = {}
        self.load_config()

    def load_config(self):
        if not os.path.exists(CONFIG_PATH):
            self.config = {}
            return

        try:
            with open(CONFIG_PATH, 'r') as f:
                self.config = json.load(f)
        except Exception as e:
            print(f"Error loading element config: {e}")
            self.config = {}

    def save_config(self):
        os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
        try:
            with open(CONFIG_PATH, 'w') as f:
                json.dump(self.config, f, indent=4)
        except Exception as e:
            print(f"Error saving element config: {e}")

    def get_element_config(self, category: str, id_val: str, gender: Optional[str] = None) -> Optional[ElementConfig]:
        try:
            elements = self.config.get("elements", {})
            category_obj = elements.get(category)
            if not category_obj:
                return None

            element_data = None
            if gender and gender in category_obj:
                element_data = category_obj[gender].get(id_val)
            else:
                element_data = category_obj.get(id_val)

            if element_data:
                return ElementConfig.from_dict(element_data)
            return None
        except Exception as e:
            print(f"Error getting element config: {e}")
            return None

    def set_element_config(self, category: str, id_val: str, config_obj: ElementConfig, gender: Optional[str] = None):
        try:
            if "elements" not in self.config:
                self.config["elements"] = {}
            
            elements = self.config["elements"]
            if category not in elements:
                elements[category] = {}
            
            category_obj = elements[category]
            
            target_dict = category_obj
            if gender:
                if gender not in category_obj:
                    category_obj[gender] = {}
                target_dict = category_obj[gender]
            
            target_dict[id_val] = config_obj.to_dict()
            self.save_config()
        except Exception as e:
            print(f"Error setting element config: {e}")

    def get_all_element_ids(self, category: str, gender: Optional[str] = None) -> List[str]:
        ids = []
        try:
            elements = self.config.get("elements", {})
            category_obj = elements.get(category)
            if not category_obj:
                return ids

            if gender and gender in category_obj:
                gender_obj = category_obj[gender]
                ids = list(gender_obj.keys())
            else:
                for key in category_obj.keys():
                    if key not in ["man", "woman"]:
                         ids.append(key)
        except Exception as e:
            print(f"Error getting element IDs: {e}")
        return ids

    def delete_element(self, category: str, id_val: str, gender: Optional[str] = None) -> bool:
        try:
            elements = self.config.get("elements", {})
            category_obj = elements.get(category)
            if not category_obj:
                return False

            if gender and gender in category_obj:
                gender_obj = category_obj[gender]
                if id_val in gender_obj:
                    del gender_obj[id_val]
                    self.save_config()
                    return True
            elif id_val in category_obj:
                del category_obj[id_val]
                self.save_config()
                return True
        except Exception as e:
            print(f"Error deleting element config: {e}")
        return False

    def get_all_categories(self) -> List[str]:
        return list(self.config.get("elements", {}).keys())
