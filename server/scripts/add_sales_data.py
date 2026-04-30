"""Add sample sales data for ML training"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime, timedelta
from pymongo import MongoClient
import random

MONGO_URI = "mongodb://localhost:27017/liquor_supply_chain"

def add_sales_data():
    client = MongoClient(MONGO_URI)
    db = client.liquor_supply_chain

    # Check existing products and warehouses
    products = list(db.products.find({'is_active': True}).limit(5))
    warehouses = list(db.warehouses.find({}).limit(3))

    if not products:
        print("No products found! Please create products first.")
        return False

    if not warehouses:
        print("No warehouses found! Please create warehouses first.")
        return False

    print(f"Found {len(products)} products and {len(warehouses)} warehouses")

    # Clear existing sales data for clean test
    db.sales_records.delete_many({})
    print("Cleared existing sales records")

    # Generate sales data for the past 60 days
    sales_types = ['retail', 'wholesale', 'batch']
    payment_methods = ['alipay', 'wechat', 'cash', 'card']
    customer_types = ['vip', 'regular', 'guest']

    sales_count = 0
    base_date = datetime.utcnow()

    for product in products:
        for warehouse in warehouses[:2]:  # Use first 2 warehouses
            # Generate 15-25 sales records per product-warehouse combination
            num_sales = random.randint(15, 25)

            for i in range(num_sales):
                sale_date = base_date - timedelta(days=random.randint(1, 60))
                quantity = random.randint(1, 20)
                unit_price = random.uniform(50, 500)
                total_amount = quantity * unit_price
                discount = random.uniform(0, 0.15) * total_amount
                actual_amount = total_amount - discount

                record = {
                    'sale_number': f"SALE-{sale_date.strftime('%Y%m%d%H%M%S')}-{random.randint(100000, 999999)}",
                    'sale_type': random.choice(sales_types),
                    'product_id': str(product['_id']),
                    'product_code': product['product_code'],
                    'product_name': product.get('name', product.get('name_en', 'Unknown')),
                    'warehouse_id': warehouse.get('warehouse_code', warehouse.get('code', 'WH001')),
                    'store_id': 'STORE001',
                    'store_name': 'Default Store',
                    'quantity': quantity,
                    'unit_price': round(unit_price, 2),
                    'total_amount': round(total_amount, 2),
                    'discount': round(discount, 2),
                    'actual_amount': round(actual_amount, 2),
                    'payment_method': random.choice(payment_methods),
                    'customer_type': random.choice(customer_types),
                    'salesperson_id': 'EMP001',
                    'salesperson_name': 'Default Salesperson',
                    'sale_date': sale_date,
                    'created_at': sale_date
                }

                db.sales_records.insert_one(record)
                sales_count += 1

    print(f"Added {sales_count} sales records successfully!")

    # Verify data
    total = db.sales_records.count_documents({})
    print(f"Total sales records in database: {total}")

    # Show aggregation by product_code and warehouse_id (which is what ML service uses)
    pipeline = [
        {
            '$group': {
                '_id': {
                    'product_code': '$product_code',
                    'warehouse_id': '$warehouse_id'
                },
                'count': {'$sum': 1},
                'total_qty': {'$sum': '$quantity'}
            }
        },
        {'$limit': 10}
    ]
    aggregated = list(db.sales_records.aggregate(pipeline))
    print("\nSales aggregation (sample):")
    for item in aggregated:
        print(f"  {item['_id']['product_code']} @ {item['_id']['warehouse_id']}: {item['count']} records, {item['total_qty']} total qty")

    return True

if __name__ == '__main__':
    success = add_sales_data()
    if success:
        print("\n✓ Sales data added successfully!")
        print("Now you can go to ML Admin page and train the model.")
    else:
        print("\n✗ Failed to add sales data. Please check the errors above.")