import os
import sqlite3
from abc import ABC, abstractmethod
from typing import Any, List, Optional

class DatabaseConnection:
    def __init__(self, db_name='shop.db'):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.db_path = os.path.join(base_dir, db_name)

    def __enter__(self):
        self.db_connection = sqlite3.connect(self.db_path)
        self.db_connection.row_factory = sqlite3.Row
        return self.db_connection

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            self.db_connection.commit()
        else:
            self.db_connection.rollback()
        self.db_connection.close()

class Repository(ABC):
    @abstractmethod
    def getById(self, entity_id: Any) -> Optional[Any]:
        pass

    @abstractmethod
    def getAll(self) -> List[Any]:
        pass

    @abstractmethod
    def save(self, entity: Any) -> bool:
        pass

    @abstractmethod
    def delete(self, entity_id: Any) -> bool:
        pass
