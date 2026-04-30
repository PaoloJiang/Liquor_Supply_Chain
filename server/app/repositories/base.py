from typing import Optional, List, Dict, Any
from datetime import datetime
from bson import ObjectId
from app.utils.db import get_db
from app.utils.validators import serialize_doc


class BaseRepository:
    @staticmethod
    def get_collection(collection_name: str):
        return get_db()[collection_name]

    @staticmethod
    def serialize(doc: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        if doc is None:
            return None
        return serialize_doc(doc)

    @staticmethod
    def serialize_list(docs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [serialize_doc(doc) for doc in docs]

    @staticmethod
    def to_object_id(id_str: str) -> Optional[ObjectId]:
        try:
            return ObjectId(id_str)
        except Exception:
            return None

    def find_by_id(self, collection_name: str, doc_id: str) -> Optional[Dict[str, Any]]:
        collection = self.get_collection(collection_name)
        object_id = self.to_object_id(doc_id)
        if not object_id:
            return None
        return self.serialize(collection.find_one({'_id': object_id}))

    def find_all(
        self,
        collection_name: str,
        query: Dict[str, Any] = None,
        skip: int = 0,
        limit: int = 50,
        sort: List = None
    ) -> List[Dict[str, Any]]:
        collection = self.get_collection(collection_name)
        query = query or {}
        cursor = collection.find(query).skip(skip).limit(limit)
        if sort:
            cursor = cursor.sort(sort)
        return self.serialize_list(list(cursor))

    def count(self, collection_name: str, query: Dict[str, Any] = None) -> int:
        collection = self.get_collection(collection_name)
        query = query or {}
        return collection.count_documents(query)

    def create(self, collection_name: str, data: Dict[str, Any]) -> Dict[str, Any]:
        collection = self.get_collection(collection_name)
        data['created_at'] = datetime.utcnow()
        data['updated_at'] = datetime.utcnow()
        result = collection.insert_one(data)
        data['_id'] = result.inserted_id
        return self.serialize(data)

    def update(
        self,
        collection_name: str,
        doc_id: str,
        data: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        collection = self.get_collection(collection_name)
        object_id = self.to_object_id(doc_id)
        if not object_id:
            return None
        data['updated_at'] = datetime.utcnow()
        collection.update_one({'_id': object_id}, {'$set': data})
        return self.find_by_id(collection_name, doc_id)

    def delete(self, collection_name: str, doc_id: str, soft: bool = True) -> bool:
        collection = self.get_collection(collection_name)
        object_id = self.to_object_id(doc_id)
        if not object_id:
            return False
        if soft:
            collection.update_one(
                {'_id': object_id},
                {'$set': {'is_active': False, 'updated_at': datetime.utcnow()}}
            )
        else:
            collection.delete_one({'_id': object_id})
        return True

    def find_one(
        self,
        collection_name: str,
        query: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        collection = self.get_collection(collection_name)
        return self.serialize(collection.find_one(query))

    def update_one(
        self,
        collection_name: str,
        query: Dict[str, Any],
        data: Dict[str, Any]
    ) -> int:
        collection = self.get_collection(collection_name)
        data['updated_at'] = datetime.utcnow()
        result = collection.update_one(query, {'$set': data})
        return result.modified_count
