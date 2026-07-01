import time
from django.conf import settings

# Helper: Get MongoDB collection reference
def get_mongo_collection(collection_name):
    # settings.mongo_db is initialized in settings.py
    try:
        db = settings.MONGO_DB
        return db[collection_name]
    except Exception as e:
        print(f"[Mongo Error] Failed to retrieve collection: {e}. Fallback enabled.")
        return None

# Simple in-memory fallback store
_mock_reviews = {}
_mock_specs = {}

def add_product_review(product_id, email, first_name, rating, comment, media_urls=None):
    if media_urls is None:
        media_urls = []
        
    review_doc = {
        "product_id": str(product_id),
        "email": email,
        "first_name": first_name,
        "rating": float(rating),
        "comment": comment,
        "media": media_urls,  # List of dicts, e.g. [{"type": "image", "url": "..."}, {"type": "video", "url": "..."}]
        "timestamp": time.time()
    }
    
    collection = get_mongo_collection("reviews")
    if collection is not None:
        try:
            collection.insert_one(review_doc)
            return True
        except Exception as e:
            print(f"[Mongo Error] Write failed: {e}. Writing to mock storage.")
    
    # Mock fallback
    pid_str = str(product_id)
    if pid_str not in _mock_reviews:
        _mock_reviews[pid_str] = []
    _mock_reviews[pid_str].append(review_doc)
    return True

def get_product_reviews(product_id):
    collection = get_mongo_collection("reviews")
    if collection is not None:
        try:
            cursor = collection.find({"product_id": str(product_id)}).sort("timestamp", -1)
            results = []
            for doc in cursor:
                doc["_id"] = str(doc["_id"])
                results.append(doc)
            return results
        except Exception as e:
            print(f"[Mongo Error] Read failed: {e}. Reading from mock storage.")
            
    # Mock fallback
    pid_str = str(product_id)
    return _mock_reviews.get(pid_str, [])

def add_product_specification(product_id, specs_dict):
    collection = get_mongo_collection("specifications")
    spec_doc = {
        "product_id": str(product_id),
        "specifications": specs_dict,
        "updated_at": time.time()
    }
    if collection is not None:
        try:
            collection.update_one({"product_id": str(product_id)}, {"$set": spec_doc}, upsert=True)
            return True
        except Exception as e:
            print(f"[Mongo Error] Write failed: {e}. Writing to mock storage.")
            
    # Mock fallback
    _mock_specs[str(product_id)] = spec_doc
    return True

def get_product_specification(product_id):
    collection = get_mongo_collection("specifications")
    if collection is not None:
        try:
            doc = collection.find_one({"product_id": str(product_id)})
            if doc:
                doc["_id"] = str(doc["_id"])
                return doc.get("specifications", {})
        except Exception as e:
            print(f"[Mongo Error] Read failed: {e}. Reading from mock storage.")
            
    # Mock fallback
    mock_doc = _mock_specs.get(str(product_id), {})
    return mock_doc.get("specifications", {})
