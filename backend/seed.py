import os
import django
import sys

# Configure django environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'luxury_core.settings')
django.setup()

from django.contrib.auth import get_user_model
from products.models import Category, Product
from products.services import add_product_specification, add_product_review

User = get_user_model()

def seed_database():
    print("[Seed] Initializing Velora MVP database seeding...")
    
    # 1. Create User accounts
    admin_email = "admin@atelier.com"
    if not User.objects.filter(email=admin_email).exists():
        admin = User.objects.create_superuser(
            email=admin_email,
            password="adminpassword123",
            first_name="Grand",
            last_name="Curator"
        )
        print(f"[Seed] Admin account created: {admin_email} / adminpassword123")
        
    seller_email = "seller@atelier.com"
    if not User.objects.filter(email=seller_email).exists():
        seller = User.objects.create_user(
            email=seller_email,
            password="sellerpassword123",
            first_name="Aurelia",
            last_name="Goldsmith",
            is_seller=True
        )
        print(f"[Seed] Seller account created: {seller_email} / sellerpassword123")

    # 2. Categories matching Velora MVP
    categories_data = [
        {"name": "Electronics", "description": "High-fidelity audio, mechanical inputs, and displays"},
        {"name": "Fashion", "description": "Tailored garments, luxury footwear, and chronometers"},
        {"name": "Home & Living", "description": "Comfort furniture, premium cookware, and artful lightings"},
        {"name": "Beauty & Personal Care", "description": "Hydrating serums, skincare, and grooming kits"},
        {"name": "Sports & Fitness", "description": "Carbon rackets, performance cycle, and yoga mats"},
        {"name": "Books", "description": "Academic books, fiction, and non-fiction publishing"},
        {"name": "Gaming", "description": "Gasket mechanical inputs, gaming computers, and chairs"}
    ]
    
    # Reset existing catalog
    Product.objects.all().delete()
    Category.objects.all().delete()
    
    categories = {}
    for cat_info in categories_data:
        cat = Category.objects.create(
            name=cat_info["name"],
            description=cat_info["description"]
        )
        categories[cat.name] = cat
        print(f"[Seed] Category created: {cat.name}")

    # 3. Expanded Product Datasets for MVP
    products_data = [
        # --- ELECTRONICS ---
        {
            "name": "AeroPhone 15 Pro",
            "category": "Electronics",
            "price": 75000.00,
            "stock": 30,
            "image_url": "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?auto=format&fit=crop&q=80&w=400",
            "description": "Next generation smartphone featuring aerospace grade titanium build, advanced neural processing unit, and ultra-high-res camera.",
            "is_bestseller": True,
            "discount_percentage": 10,
            "sub_category": "Smartphones",
            "brand": "Aero",
            "specs": {"Display": "6.7 inch Super Retina", "Processor": "Neural Bionic A18", "Storage": "256 GB", "Color": "Titanium Gray"},
            "reviews": [
                {"name": "Aria", "rating": 5.0, "comment": "Absolutely fast. The battery easily lasts two days, and the camera is majestic.", "media": []}
            ]
        },
        {
            "name": "ProBook X Carbon",
            "category": "Electronics",
            "price": 120000.00,
            "stock": 12,
            "image_url": "https://images.unsplash.com/photo-1496181130204-7552cc14ac1a?auto=format&fit=crop&q=80&w=400",
            "description": "Ultra-thin carbon fiber composite laptop delivering high performance compilation speeds with dual fan silent cooling.",
            "is_bestseller": False,
            "discount_percentage": 5,
            "sub_category": "Laptops",
            "brand": "Atelier",
            "specs": {"RAM": "32 GB LPDDR5", "Storage": "1 TB SSD", "CPU": "Intel Ultra 7", "Battery": "15 Hours"},
            "reviews": []
        },
        {
            "name": "Vitals Tracker Active",
            "category": "Electronics",
            "price": 15000.00,
            "stock": 50,
            "image_url": "https://images.unsplash.com/photo-1508685096489-7aacd43bd3b1?auto=format&fit=crop&q=80&w=400",
            "description": "Smart watch with continuous vitals scanning, sleep cycle tracking, ECG monitors, and water resistance up to 50 meters.",
            "is_bestseller": True,
            "discount_percentage": 20,
            "sub_category": "Smart Watches",
            "brand": "Vitals",
            "specs": {"Screen": "Always-On OLED", "Battery": "7 Days", "Sensors": "Heart, ECG, SpO2", "Strap": "Fluoroelastomer"},
            "reviews": []
        },
        # --- FASHION ---
        {
            "name": "Vintage Cotton T-Shirt",
            "category": "Fashion",
            "price": 1200.00,
            "stock": 100,
            "image_url": "https://images.unsplash.com/photo-1521572267360-ee0c2909d518?auto=format&fit=crop&q=80&w=400",
            "description": "Heavyweight premium cotton t-shirt with custom vintage texture, breathable knit, and drop-shoulder silhouette.",
            "is_bestseller": True,
            "discount_percentage": 15,
            "sub_category": "Men",
            "brand": "Atelier Apparel",
            "specs": {"Material": "100% Organic Cotton", "Weight": "280 GSM", "Fit": "Oversized", "Origin": "India"},
            "reviews": [
                {"name": "Gavin", "rating": 5.0, "comment": "Incredibly thick and fits perfectly. Best shirt I own.", "media": []}
            ]
        },
        {
            "name": "Floral Evening Dress",
            "category": "Fashion",
            "price": 3500.00,
            "stock": 25,
            "image_url": "https://images.unsplash.com/photo-1595777457583-95e059d581b8?auto=format&fit=crop&q=80&w=400",
            "description": "Hand-stitched evening dress featuring flowy floral patterns, premium silk georgette layer, and open back design.",
            "is_bestseller": False,
            "discount_percentage": 10,
            "sub_category": "Women",
            "brand": "Aurelia",
            "specs": {"Fabric": "Silk Georgette", "Knit": "Handloom weave", "Length": "Maxi", "Color": "Pastel Pink"},
            "reviews": []
        },
        # --- HOME & LIVING ---
        {
            "name": "Ergonomic Office Chair",
            "category": "Home & Living",
            "price": 14000.00,
            "stock": 15,
            "image_url": "https://images.unsplash.com/photo-1505797149-43b0069ec26b?auto=format&fit=crop&q=80&w=400",
            "description": "High back office chair with adjustable lumbar support, 3D armrests, breathable mesh, and heavy duty aluminum base.",
            "is_bestseller": True,
            "discount_percentage": 25,
            "sub_category": "Furniture",
            "brand": "ComfortLabs",
            "specs": {"Frame": "Aluminum & Steel", "Mesh": "Korean Wintex", "Max Load": "150 kg", "Recline": "135 degrees"},
            "reviews": []
        },
        {
            "name": "Smart Ambient Lamp",
            "category": "Home & Living",
            "price": 4500.00,
            "stock": 40,
            "image_url": "https://images.unsplash.com/photo-1507473885765-e6ed057f782c?auto=format&fit=crop&q=80&w=400",
            "description": "LED ambient desk lamp supporting 16 million colors, automated brightness adjusting, and app compatibility.",
            "is_bestseller": False,
            "discount_percentage": 0,
            "sub_category": "Lighting",
            "brand": "Glow",
            "specs": {"Power": "12W LED", "Lumens": "800lm", "Connection": "WiFi 2.4GHz", "Colors": "RGBW"},
            "reviews": []
        },
        # --- BEAUTY & PERSONAL CARE ---
        {
            "name": "Hyaluronic Acid Serum",
            "category": "Beauty & Personal Care",
            "price": 1800.00,
            "stock": 120,
            "image_url": "https://images.unsplash.com/photo-1620916566398-39f1143ab7be?auto=format&fit=crop&q=80&w=400",
            "description": "Deep hydrating face serum containing pure botanical extracts, multi-weight hyaluronic acid, and vitamin B5.",
            "is_bestseller": True,
            "discount_percentage": 30,
            "sub_category": "Skincare",
            "brand": "Skinsmith",
            "specs": {"Volume": "30 ml", "Ingredients": "Hyaluronic Acid 2%, Vitamin B5", "Skin Type": "All Skin Types"},
            "reviews": [
                {"name": "Sophia", "rating": 5.0, "comment": "Locks moisture instantly. Highly recommend for dry skins.", "media": []}
            ]
        },
        {
            "name": "Pro Beard Grooming Kit",
            "category": "Beauty & Personal Care",
            "price": 2800.00,
            "stock": 35,
            "image_url": "https://images.unsplash.com/photo-1503951914875-452162b0f3f1?auto=format&fit=crop&q=80&w=400",
            "description": "Complete grooming kit including high-torque cordless beard trimmer, organic beard oil, wooden comb, and scissors.",
            "is_bestseller": False,
            "discount_percentage": 10,
            "sub_category": "Grooming Kits",
            "brand": "Barber Pro",
            "specs": {"Trimmer Guard": "0.5mm to 10mm", "Trimmer Battery": "90 mins cordless", "Oil Ingredients": "Argan & Jojoba"},
            "reviews": []
        },
        # --- SPORTS & FITNESS ---
        {
            "name": "Adjustable Steel Dumbbells",
            "category": "Sports & Fitness",
            "price": 8500.00,
            "stock": 20,
            "image_url": "https://images.unsplash.com/photo-1638536532686-d610adfc8e5c?auto=format&fit=crop&q=80&w=400",
            "description": "Space-saving steel dumbbells with dial mechanisms to adjust weights from 2.5 kg up to 24 kg instantly.",
            "is_bestseller": True,
            "discount_percentage": 20,
            "sub_category": "Gym Equipment",
            "brand": "PowerGrip",
            "specs": {"Weight Range": "2.5kg to 24kg", "Material": "Silicon Steel & Nylon", "Grip": "Knurled Chrome"},
            "reviews": []
        },
        {
            "name": "Eco-friendly Cork Yoga Mat",
            "category": "Sports & Fitness",
            "price": 2200.00,
            "stock": 60,
            "image_url": "https://images.unsplash.com/photo-1592432678016-e910b452f9a2?auto=format&fit=crop&q=80&w=400",
            "description": "Non-slip yoga mat made from natural organic cork and tree rubber backing, providing optimal grip and joint cushioning.",
            "is_bestseller": False,
            "discount_percentage": 12,
            "sub_category": "Yoga Mats",
            "brand": "ZenFlow",
            "specs": {"Thickness": "5 mm", "Material": "Natural Cork & Tree Rubber", "Size": "183cm x 61cm", "Weight": "2.2kg"},
            "reviews": []
        },
        {
            "name": "Carbon Frame Road Cycle",
            "category": "Sports & Fitness",
            "price": 45000.00,
            "stock": 8,
            "image_url": "https://images.unsplash.com/photo-1485965120184-e220f721d03e?auto=format&fit=crop&q=80&w=400",
            "description": "Professional performance cycles crafted with military-grade carbon composite frame, high-speed gears, and hydraulic disc brakes.",
            "is_bestseller": True,
            "discount_percentage": 15,
            "sub_category": "Cycling",
            "brand": "Apex Cycles",
            "specs": {"Frame": "Toray Carbon Fiber", "Gears": "Shimano 105 22-Speed", "Brakes": "Hydraulic Disc", "Weight": "8.4 kg"},
            "reviews": []
        },
        # --- BOOKS ---
        {
            "name": "The Shadow Key (Fantasy Novel)",
            "category": "Books",
            "price": 800.00,
            "stock": 70,
            "image_url": "https://images.unsplash.com/photo-1543002588-bfa74002ed7e?auto=format&fit=crop&q=80&w=400",
            "description": "Gothic fantasy novel telling the story of secret guilds and ancient magic hidden beneath the NYC metro systems.",
            "is_bestseller": True,
            "discount_percentage": 0,
            "sub_category": "Fiction",
            "brand": "Midnight Prints",
            "specs": {"Author": "Maya Sterling", "Format": "Hardcover Linen", "Pages": "412 pages", "Year": "2025"},
            "reviews": [
                {"name": "Olivia", "rating": 5.0, "comment": "Thought-provoking worldbuilding and gorgeous imagery. Must read!", "media": []}
            ]
        },
        {
            "name": "Introduction to Neural Networks",
            "category": "Books",
            "price": 1500.00,
            "stock": 30,
            "image_url": "https://images.unsplash.com/photo-1532012197267-da84d127e765?auto=format&fit=crop&q=80&w=400",
            "description": "Academic textbook outlining artificial intelligence algorithms, gradient descent backpropagation, and transformers architecture.",
            "is_bestseller": False,
            "discount_percentage": 10,
            "sub_category": "Academic Books",
            "brand": "Atelier Press",
            "specs": {"Author": "Dr. Marcus Vance", "Binding": "Paperback", "Pages": "320 pages", "Publisher": "Atelier Press"},
            "reviews": []
        },
        # --- GAMING ---
        {
            "name": "Apex Mechanical Keyboard",
            "category": "Gaming",
            "price": 6500.00,
            "stock": 15,
            "image_url": "https://images.unsplash.com/photo-1587829741301-dc798b83add3?auto=format&fit=crop&q=80&w=400",
            "description": "Gasket-mounted hot-swappable gaming keyboard featuring linear mechanical switches and customized brass plate inserts.",
            "is_bestseller": True,
            "discount_percentage": 25,
            "sub_category": "Keyboards",
            "brand": "Apex",
            "specs": {"Switches": "Linear Silent Jades", "Mounting": "Gasket Mount", "Layout": "75% ANSI", "RGB": "Per-key addressable"},
            "reviews": []
        },
        {
            "name": "Glowmorphic Gaming Mouse",
            "category": "Gaming",
            "price": 4200.00,
            "stock": 25,
            "image_url": "https://images.unsplash.com/photo-1615663245857-ac93bb7c39e7?auto=format&fit=crop&q=80&w=400",
            "description": "Translucent shell gaming mouse with 26K optical sensor, 4000Hz polling rate, and adjustable RGB lighting.",
            "is_bestseller": False,
            "discount_percentage": 0,
            "sub_category": "Mouse",
            "brand": "Apex",
            "specs": {"Weight": "58 grams", "Sensor": "Optical 26,000 DPI", "Polling Rate": "4000Hz", "Connection": "2.4GHz Wireless"},
            "reviews": [
                {"name": "Ethan", "rating": 4.5, "comment": "Glides effortlessly. Polling rate makes movement incredibly smooth.", "media": []}
            ]
        }
    ]

    for p_info in products_data:
        prod = Product.objects.create(
            name=p_info["name"],
            category=categories[p_info["category"]],
            price=p_info["price"],
            stock=p_info["stock"],
            image_url=p_info["image_url"],
            description=p_info["description"],
            is_bestseller=p_info["is_bestseller"],
            discount_percentage=p_info["discount_percentage"],
            sub_category=p_info["sub_category"],
            brand=p_info["brand"]
        )
        print(f"[Seed] Product created: {prod.name}")
        # Add MongoDB Specifications
        add_product_specification(prod.id, p_info["specs"])
        # Add MongoDB Reviews
        for r in p_info["reviews"]:
            add_product_review(
                product_id=prod.id,
                email=f"{r['name'].lower()}@test.com",
                first_name=r["name"],
                rating=r["rating"],
                comment=r["comment"],
                media_urls=r["media"]
            )

    print("[Seed] Velora MVP database seeding completed successfully.")

if __name__ == "__main__":
    seed_database()
