import json
import os
from datetime import datetime
from typing import List, Dict, Optional

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'persons_database.json')

class Person:
    def __init__(self, name: str = "", gender: str = "", age: int = 0):
        self.rollNumber: str = ""
        self.name: str = name
        self.gender: str = gender
        self.age: int = age
        self.dateAdded: str = datetime.now().strftime("%Y-%m-%d")
        self.facialElements: Dict[str, str] = {}
        self.customAdjustments: Dict[str, Dict[str, float]] = {}
        self.metadata: Dict[str, str] = {}

    def to_dict(self):
        return {
            "rollNumber": self.rollNumber,
            "name": self.name,
            "gender": self.gender,
            "age": self.age,
            "dateAdded": self.dateAdded,
            "facialElements": self.facialElements,
            "customAdjustments": self.customAdjustments,
            "metadata": self.metadata
        }

    @classmethod
    def from_dict(cls, data: dict):
        person = cls()
        person.rollNumber = data.get("rollNumber", "")
        person.name = data.get("name", "")
        person.gender = data.get("gender", "")
        person.age = data.get("age", 0)
        person.dateAdded = data.get("dateAdded", "")
        person.facialElements = data.get("facialElements", {})
        person.customAdjustments = data.get("customAdjustments", {})
        person.metadata = data.get("metadata", {})
        return person

class PersonDatabaseManager:
    def __init__(self):
        self.database: dict = {"nextRollNumber": {"male": 1, "female": 1}, "persons": []}
        self.load_database()

    def load_database(self):
        if not os.path.exists(DB_PATH):
            self.initialize_database()
            return

        try:
            with open(DB_PATH, 'r') as f:
                self.database = json.load(f)
        except Exception as e:
            print(f"Error loading database: {e}")
            self.initialize_database()

    def initialize_database(self):
        self.database = {
            "nextRollNumber": {
                "male": 1,
                "female": 1
            },
            "persons": []
        }
        self.save_database()

    def save_database(self):
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        try:
            with open(DB_PATH, 'w') as f:
                json.dump(self.database, f, indent=4)
        except Exception as e:
            print(f"Error saving database: {e}")

    def generate_roll_number(self, gender: str) -> str:
        current_year = datetime.now().year
        gender_key = "male" if gender.lower() in ["male", "man", "boy"] else "female"
        
        # Determine strict gender key for counter
        counter_key = "male" if gender_key == "male" else "female"
        
        next_number = self.database["nextRollNumber"].get(counter_key, 1)
        prefix = "M" if gender_key == "male" else "F"
        
        roll_number = f"{prefix}{current_year}{next_number:03d}"
        
        self.database["nextRollNumber"][counter_key] = next_number + 1
        return roll_number

    def add_person(self, person: Person) -> bool:
        if not person.rollNumber:
            person.rollNumber = self.generate_roll_number(person.gender)

        # Check duplicate
        if self.get_person_by_roll_number(person.rollNumber):
            print(f"Person with roll number {person.rollNumber} already exists")
            return False

        self.database["persons"].append(person.to_dict())
        self.save_database()
        return True

    def get_person_by_roll_number(self, roll_number: str) -> Optional[Person]:
        if not roll_number:
            return None
        
        # Check for shortcuts (e.g., F1 -> F2025001) is omitted for brevity but can be added if needed
        # For now, strict matching
        
        for p_data in self.database["persons"]:
            if p_data.get("rollNumber") == roll_number:
                return Person.from_dict(p_data)
        return None

    def get_all_persons(self) -> List[Person]:
        return [Person.from_dict(p) for p in self.database["persons"]]

    def delete_person(self, roll_number: str) -> bool:
        for i, p_data in enumerate(self.database["persons"]):
            if p_data.get("rollNumber") == roll_number:
                self.database["persons"].pop(i)
                self.save_database()
                return True
        return False
