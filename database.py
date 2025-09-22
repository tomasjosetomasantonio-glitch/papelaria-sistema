import json
import os
from typing import Dict, List, Any

class JSONDatabase:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
        self.tables = {
            "users": os.path.join(data_dir, "users.json"),
            "products": os.path.join(data_dir, "products.json"),
            "sales": os.path.join(data_dir, "sales.json"),
            "config": os.path.join(data_dir, "config.json")
        }
        
        # Initialize files if they don't exist
        for table, file_path in self.tables.items():
            if not os.path.exists(file_path):
                with open(file_path, 'w') as f:
                    json.dump([], f)
    
    def read(self, table: str) -> List[Dict[str, Any]]:
        with open(self.tables[table], 'r') as f:
            return json.load(f)
    
    def write(self, table: str, data: List[Dict[str, Any]]) -> None:
        with open(self.tables[table], 'w') as f:
            json.dump(data, f, indent=4)
    
    def insert(self, table: str, record: Dict[str, Any]) -> None:
        data = self.read(table)
        # Generate ID if not provided
        if 'id' not in record:
            record['id'] = len(data) + 1
        data.append(record)
        self.write(table, data)
    
    def update(self, table: str, record_id: int, updates: Dict[str, Any]) -> bool:
        data = self.read(table)
        for record in data:
            if record.get('id') == record_id:
                record.update(updates)
                self.write(table, data)
                return True
        return False
    
    def delete(self, table: str, record_id: int) -> bool:
        data = self.read(table)
        for i, record in enumerate(data):
            if record.get('id') == record_id:
                del data[i]
                self.write(table, data)
                return True
        return False
    
    def find(self, table: str, **kwargs) -> List[Dict[str, Any]]:
        data = self.read(table)
        results = []
        for record in data:
            match = True
            for key, value in kwargs.items():
                if record.get(key) != value:
                    match = False
                    break
            if match:
                results.append(record)
        return results
    
    def find_one(self, table: str, **kwargs) -> Dict[str, Any] or None:
        results = self.find(table, **kwargs)
        return results[0] if results else None

# Global database instance
db = JSONDatabase()