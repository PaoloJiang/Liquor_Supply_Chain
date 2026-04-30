"""Check sales data format"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pymongo import MongoClient

MONGO_URI = "mongodb://localhost:27017/liquor_supply_chain"

def check_sales_data():
    client = MongoClient(MONGO_URI)
    db = client.liquor_supply_chain
    
    count = db.sales_records.count_documents({})
    print(f'Total sales records: {count}')
    
    if count > 0:
        sample = db.sales_records.find_one({})
        print(f'\nSample record keys: {list(sample.keys())}')
        print(f'Sale date type: {type(sample.get("sale_date"))}')
        print(f'Sale date value: {sample.get("sale_date")}')
        
        # Check if sale_date is a string or datetime
        sale_date = sample.get('sale_date')
        if isinstance(sale_date, str):
            print('Sale date is a STRING')
        elif hasattr(sale_date, 'strftime'):
            print(f'Sale date is a DATETIME: {sale_date}')
        else:
            print(f'Sale date is: {type(sale_date)}')

if __name__ == '__main__':
    check_sales_data()
