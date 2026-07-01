from fastapi import APIRouter, Query, File, UploadFile, HTTPException
from typing import List, Dict, Any
import io
from PIL import Image
import numpy as np

from config import get_postgres_connection

router = APIRouter()

# Helper: Fetch all products from PostgreSQL database
def fetch_all_products() -> List[Dict[str, Any]]:
    conn = get_postgres_connection()
    if not conn:
        return []
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, name, description, price, image_url FROM products_product")
        rows = cur.fetchall()
        products = []
        for r in rows:
            products.append({
                "id": r[0],
                "name": r[1],
                "description": r[2],
                "price": float(r[3]),
                "image_url": r[4]
            })
        cur.close()
        conn.close()
        return products
    except Exception as e:
        print(f"[FastAPI DB Fetch Error] {e}")
        return []

@router.get("/")
def smart_search(
    q: str = Query("", description="Search text / Voice transcript query"),
    type: str = Query("text", description="Type of search (text, voice, image)")
):
    products = fetch_all_products()
    if not products:
        return {"product_ids": []}

    query = q.lower().strip()
    if not query:
        # Return trending / all products
        return {"product_ids": [p["id"] for p in products[:5]]}

    # Lightweight similarity scoring: calculate search match weight
    scored_products = []
    for p in products:
        score = 0
        name = p["name"].lower()
        desc = p["description"].lower()
        
        # Exact match
        if query in name:
            score += 10
        # Partial match
        for word in query.split():
            if word in name:
                score += 3
            if word in desc:
                score += 1
                
        if score > 0:
            scored_products.append((p["id"], score))
            
    # Sort by score descending
    scored_products.sort(key=lambda x: x[1], reverse=True)
    product_ids = [item[0] for item in scored_products]

    return {
        "search_type": type,
        "query": q,
        "product_ids": product_ids
    }

@router.post("/image")
async def search_by_image(file: UploadFile = File(...)):
    # Verify file is image
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Uploaded file must be a valid image")

    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert('RGB')
        
        # Analyze image to extract visual features (dominant color)
        # Resize to speed up calculation
        image = image.resize((50, 50))
        img_array = np.array(image)
        
        # Calculate average RGB values
        avg_r = np.mean(img_array[:, :, 0])
        avg_g = np.mean(img_array[:, :, 1])
        avg_b = np.mean(img_array[:, :, 2])
        
        # Map average RGB colors to tag keywords: Black, Gold, Purple, White, etc.
        color_tag = "other"
        # Golden colors (high red & green, low blue)
        if avg_r > 150 and avg_g > 120 and avg_b < 100:
            color_tag = "gold"
        # Purple colors (high red & blue, lower green)
        elif avg_r > 100 and avg_b > 120 and avg_g < 100:
            color_tag = "purple"
        # Black/Dark colors (low overall luminance)
        elif avg_r < 60 and avg_g < 60 and avg_b < 60:
            color_tag = "black"
        # White/Light colors (high overall luminance)
        elif avg_r > 200 and avg_g > 200 and avg_b > 200:
            color_tag = "white"

        print(f"[Image Search Color Feature] RGB: ({avg_r:.1f}, {avg_g:.1f}, {avg_b:.1f}) -> Tag: {color_tag}")
        
        # Query products matching color tag
        products = fetch_all_products()
        matched_ids = []
        
        for p in products:
            text = (p["name"] + " " + p["description"]).lower()
            if color_tag != "other" and color_tag in text:
                matched_ids.append(p["id"])
                
        # If no specific tags match, return top products
        if not matched_ids:
            matched_ids = [p["id"] for p in products[:4]]
            
        return {
            "image_filename": file.filename,
            "detected_dominant_color": f"RGB({int(avg_r)}, {int(avg_g)}, {int(avg_b)})",
            "mapped_tag": color_tag,
            "product_ids": matched_ids
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process image: {str(e)}")
