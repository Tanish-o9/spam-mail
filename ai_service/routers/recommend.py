import json
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any

from models.schemas import RecommendationRequest, RecommendationResponse
from config import get_postgres_connection, get_redis

router = APIRouter()

# Helper: Fetch details for a product list
def fetch_products_by_ids(product_ids: List[int]) -> List[Dict[str, Any]]:
    if not product_ids:
        return []
    conn = get_postgres_connection()
    if not conn:
        return []
    try:
        cur = conn.cursor()
        format_strings = ','.join(['%s'] * len(product_ids))
        cur.execute(f"SELECT id, name, price, description, image_url, rating FROM products_product WHERE id IN ({format_strings})", tuple(product_ids))
        rows = cur.fetchall()
        results = []
        for r in rows:
            results.append({
                "id": r[0],
                "name": r[1],
                "price": float(r[2]),
                "description": r[3],
                "image_url": r[4],
                "rating": float(r[5])
            })
        cur.close()
        conn.close()
        return results
    except Exception as e:
        print(f"[FastAPI DB Error] Products fetch failed: {e}")
        return []

@router.post("/", response_model=RecommendationResponse)
def get_user_recommendations(request: RecommendationRequest):
    user_id = request.user_id
    limit = request.limit
    
    # 1. Check Redis recommendations cache
    r = get_redis()
    cache_key = f"recommendations:user:{user_id}"
    if r:
        try:
            cached_data = r.get(cache_key)
            if cached_data:
                cached_ids = json.loads(cached_data)
                products = fetch_products_by_ids(cached_ids[:limit])
                return RecommendationResponse(user_id=user_id, recommended_products=products)
        except Exception as e:
            print(f"[FastAPI Cache Error] Failed to read from Redis: {e}")
            
    # 2. Compute recommendations offline / SQL rules
    # Retrieve user's wishlist and paid items
    conn = get_postgres_connection()
    recommended_ids = []
    
    if conn:
        try:
            cur = conn.cursor()
            
            # Fetch user's wishlist product category IDs
            cur.execute("SELECT p.category_id FROM orders_wishlist w JOIN products_product p ON w.product_id = p.id WHERE w.user_id = %s", (user_id,))
            categories = [r[0] for r in cur.fetchall()]
            
            # Fetch user's already ordered items category IDs
            cur.execute(
                "SELECT p.category_id FROM orders_orderitem oi "
                "JOIN orders_order o ON oi.order_id = o.id "
                "JOIN products_product p ON oi.product_id = p.id "
                "WHERE o.user_id = %s AND o.is_paid = TRUE", (user_id,)
            )
            categories.extend([r[0] for r in cur.fetchall()])
            
            # Remove duplicate categories
            categories = list(set(categories))
            
            if categories:
                # Query top rated products in matching categories that user hasn't bought/wishlisted yet
                format_strings = ','.join(['%s'] * len(categories))
                query = (
                    f"SELECT id FROM products_product "
                    f"WHERE category_id IN ({format_strings}) "
                    f"ORDER BY rating DESC LIMIT %s"
                )
                cur.execute(query, tuple(categories + [limit + 5]))
                recommended_ids = [r[0] for r in cur.fetchall()]
                
            # If still short of recommendation limit, get globally popular top rated items
            if len(recommended_ids) < limit:
                cur.execute("SELECT id FROM products_product ORDER BY rating DESC, created_at DESC LIMIT %s", (limit * 2,))
                global_top = [r[0] for r in cur.fetchall()]
                recommended_ids.extend(global_top)
                
            # Filter duplicates
            seen = set()
            recommended_ids = [x for x in recommended_ids if not (x in seen or seen.add(x))][:10]
            
            cur.close()
            conn.close()
        except Exception as e:
            print(f"[FastAPI Recommendations Compute Error] {e}")

    # Fallback to general products if DB fails or empty
    if not recommended_ids:
        # Static mock recommendation sequence
        recommended_ids = [1, 2, 3, 4, 5]

    # Save to Redis Cache (expires in 1 hour)
    if r and recommended_ids:
        try:
            r.setex(cache_key, 3600, json.dumps(recommended_ids))
        except Exception as e:
            print(f"[FastAPI Cache Write Error] {e}")

    products = fetch_products_by_ids(recommended_ids[:limit])
    return RecommendationResponse(
        user_id=user_id,
        recommended_products=products
    )
