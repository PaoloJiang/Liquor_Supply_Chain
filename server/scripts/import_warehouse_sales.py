"""
Import Warehouse and Retail Sales CSV data into MongoDB
Dataset: https://catalog.data.gov/dataset/warehouse-and-retail-sales
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime
import pandas as pd
from pymongo import MongoClient, ASCENDING, TEXT
import time

# MongoDB connection
MONGO_URI = "mongodb://localhost:27017/liquor_supply_chain"

def get_db():
    client = MongoClient(MONGO_URI)
    return client.liquor_supply_chain

# CSV file path - adjust as needed
# Try multiple possible locations
possible_paths = [
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'Warehouse_and_Retail_Sales.csv'),
    os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Warehouse_and_Retail_Sales.csv'),
    'D:/Liquor_Supply_Chain/Warehouse_and_Retail_Sales.csv',
    'D:\\Liquor_Supply_Chain\\Warehouse_and_Retail_Sales.csv',
]
CSV_PATH = None
for p in possible_paths:
    if os.path.exists(p):
        CSV_PATH = p
        break
if CSV_PATH is None:
    CSV_PATH = possible_paths[0]  # Use first as default

DEFAULT_WAREHOUSE_ID = 'WH-001'
DEFAULT_STORE_ID = 'STORE-001'

def clear_existing_data(db):
    """Clear existing data before import"""
    print("\n=== Clearing Existing Data ===")
    print(f"  Products deleted: {db.products.delete_many({}).deleted_count}")
    print(f"  Suppliers deleted: {db.suppliers.delete_many({}).deleted_count}")
    print(f"  Sales records deleted: {db.sales_records.delete_many({}).deleted_count}")

def create_indexes(db):
    """Create indexes for better query performance"""
    print("Creating indexes...")

    # Products indexes
    db.products.create_index([('product_code', ASCENDING)], unique=True)
    db.products.create_index([('category', ASCENDING)])
    db.products.create_index([('name', TEXT)])

    # Sales records indexes
    db.sales_records.create_index([('product_code', ASCENDING), ('sale_date', ASCENDING)])
    db.sales_records.create_index([('sale_date', ASCENDING)])
    db.sales_records.create_index([('warehouse_id', ASCENDING)])

    # Suppliers indexes
    db.suppliers.create_index([('code', ASCENDING)], unique=True)

    print("Indexes created successfully")

def import_products(df, db):
    """Import unique products from CSV"""
    print("\n=== Importing Products ===")

    # Check if products already exist
    existing_count = db.products.count_documents({})
    print(f"Existing products: {existing_count}")

    if existing_count > 30000:
        print("Products already imported, skipping...")
        return 0

    # Get unique products
    unique_products = df.drop_duplicates(subset=['ITEM CODE'])[['ITEM CODE', 'ITEM DESCRIPTION', 'ITEM TYPE', 'SUPPLIER']]

    products = []
    for _, row in unique_products.iterrows():
        product = {
            'product_code': str(row['ITEM CODE']),
            'code': str(row['ITEM CODE']),
            'name': str(row['ITEM DESCRIPTION']),
            'name_en': '',
            'category': str(row['ITEM TYPE']) if pd.notna(row['ITEM TYPE']) else 'OTHER',
            'brand': str(row['SUPPLIER']) if pd.notna(row['SUPPLIER']) else 'Unknown',
            'origin': 'Unknown',
            'alcohol_content': 0,
            'specification': '',
            'unit': '瓶',
            'unit_price': 0,
            'cost_price': 0,
            'supplier': str(row['SUPPLIER']) if pd.notna(row['SUPPLIER']) else 'Unknown',
            'description': '',
            'image_url': '',
            'is_active': True,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        products.append(product)

    # Bulk insert with ignore Duplicates
    try:
        db.products.insert_many(products, ordered=False)
    except Exception as e:
        pass  # Some duplicates may fail, that's OK

    new_count = db.products.count_documents({})
    print(f"Products after import: {new_count}")
    print(f"New products added: {new_count - existing_count}")

    return len(products)

def import_suppliers(df, db):
    """Import unique suppliers from CSV"""
    print("\n=== Importing Suppliers ===")

    unique_suppliers = df['SUPPLIER'].dropna().unique()

    # Clear existing suppliers first
    db.suppliers.delete_many({})

    suppliers = []
    for i, supplier_name in enumerate(unique_suppliers):
        supplier_code = f"SUP-{str(i+1).zfill(4)}"
        supplier = {
            'code': supplier_code,
            'name': str(supplier_name),
            'contact': '',
            'phone': f'PHONE-{i+1}',  # Unique phone to avoid duplicate key error
            'email': '',
            'address': '',
            'category': '酒类',
            'is_active': True,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        suppliers.append(supplier)

    if suppliers:
        db.suppliers.insert_many(suppliers)

    new_count = db.suppliers.count_documents({})
    print(f"Suppliers imported: {new_count}")

    return len(suppliers)

def import_sales_records(df, db):
    """Import sales records from CSV"""
    print("\n=== Importing Sales Records ===")

    # Filter out rows with zero sales
    df_sales = df[(df['RETAIL SALES'] > 0) | (df['RETAIL TRANSFERS'] > 0) | (df['WAREHOUSE SALES'] > 0)].copy()

    print(f"Rows with sales: {len(df_sales)}")

    existing_count = db.sales_records.count_documents({})

    # Prepare bulk insert
    batch_size = 5000
    batch = []
    total_imported = 0

    for _, row in df_sales.iterrows():
        try:
            sale_date = datetime(int(row['YEAR']), int(row['MONTH']), 1)

            # Get product to link by product_id
            product = db.products.find_one({'product_code': str(row['ITEM CODE'])})
            product_id = str(product['_id']) if product else None

            record = {
                'sale_number': f"SALE-{int(row['YEAR'])}{int(row['MONTH']):02d}-{int(row['ITEM CODE'])}",
                'sale_type': 'retail',
                'product_id': product_id,
                'product_code': str(row['ITEM CODE']),
                'product_name': str(row['ITEM DESCRIPTION']) if pd.notna(row['ITEM DESCRIPTION']) else '',
                'warehouse_id': DEFAULT_WAREHOUSE_ID,
                'store_id': DEFAULT_STORE_ID,
                'store_name': 'System Import',
                'quantity': float(row['RETAIL SALES']) + float(row['RETAIL TRANSFERS']) + float(row['WAREHOUSE SALES']),
                'unit_price': 0,
                'total_amount': float(row['RETAIL SALES']) + float(row['RETAIL TRANSFERS']) + float(row['WAREHOUSE SALES']),
                'discount': 0,
                'actual_amount': float(row['RETAIL SALES']) + float(row['RETAIL TRANSFERS']) + float(row['WAREHOUSE SALES']),
                'payment_method': 'cash',
                'customer_type': 'regular',
                'salesperson_id': None,
                'salesperson_name': 'System Import',
                'sale_date': sale_date,
                'year': int(row['YEAR']),
                'month': int(row['MONTH']),
                'retail_sales': float(row['RETAIL SALES']) if pd.notna(row['RETAIL SALES']) else 0,
                'retail_transfers': float(row['RETAIL TRANSFERS']) if pd.notna(row['RETAIL TRANSFERS']) else 0,
                'warehouse_sales': float(row['WAREHOUSE SALES']) if pd.notna(row['WAREHOUSE SALES']) else 0,
                'supplier': str(row['SUPPLIER']) if pd.notna(row['SUPPLIER']) else '',
                'category': str(row['ITEM TYPE']) if pd.notna(row['ITEM TYPE']) else '',
                'created_at': datetime.utcnow(),
                'updated_at': datetime.utcnow()
            }
            batch.append(record)

            if len(batch) >= batch_size:
                db.sales_records.insert_many(batch)
                total_imported += len(batch)
                print(f"  Inserted {total_imported} records...")
                batch = []

        except Exception as e:
            continue

    # Insert remaining
    if batch:
        db.sales_records.insert_many(batch)
        total_imported += len(batch)

    new_count = db.sales_records.count_documents({})
    print(f"Total sales records after import: {new_count}")
    print(f"New records imported: {new_count - existing_count}")

    return total_imported

def create_warehouses(db):
    """Ensure default warehouse exists"""
    print("\n=== Creating Warehouses ===")

    warehouse = {
        'code': DEFAULT_WAREHOUSE_ID,
        'warehouse_code': DEFAULT_WAREHOUSE_ID,
        'name': '主仓库',
        'city': '默认城市',
        'address': '默认地址',
        'manager': '系统管理员',
        'phone': '000-000-0000',
        'capacity': 100000,
        'current_stock': 0,
        'is_active': True,
        'created_at': datetime.utcnow(),
        'updated_at': datetime.utcnow()
    }

    db.warehouses.update_one(
        {'code': DEFAULT_WAREHOUSE_ID},
        {'$set': warehouse},
        upsert=True
    )

    print(f"Warehouse {DEFAULT_WAREHOUSE_ID} ready")

def main():
    print("=" * 60)
    print("Warehouse and Retail Sales Data Import")
    print("=" * 60)

    start_time = time.time()

    # Load CSV
    print(f"\nLoading CSV from: {CSV_PATH}")
    if not os.path.exists(CSV_PATH):
        print(f"ERROR: CSV file not found at {CSV_PATH}")
        print("Please download from: https://catalog.data.gov/dataset/warehouse-and-retail-sales")
        return False

    df = pd.read_csv(CSV_PATH)
    print(f"CSV loaded: {len(df)} rows")

    # Connect to MongoDB
    db = get_db()

    # Clear existing data first
    clear_existing_data(db)

    # Create indexes
    create_indexes(db)

    # Create warehouses
    create_warehouses(db)

    # Import data
    import_products(df, db)
    # Skip suppliers - not needed for ML training
    # import_suppliers(df, db)
    import_sales_records(df, db)

    # Summary
    print("\n" + "=" * 60)
    print("Import Summary")
    print("=" * 60)
    print(f"Products: {db.products.count_documents({})}")
    print(f"Suppliers: {db.suppliers.count_documents({})}")
    print(f"Sales Records: {db.sales_records.count_documents({})}")
    print(f"Warehouses: {db.warehouses.count_documents({})}")

    elapsed = time.time() - start_time
    print(f"\nTotal time: {elapsed:.2f} seconds")

    return True

if __name__ == '__main__':
    success = main()
    if success:
        print("\n[OK] Data import completed successfully!")
    else:
        print("\n[ERROR] Data import failed!")
