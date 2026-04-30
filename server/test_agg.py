import sys, os
sys.path.insert(0, 'D:/Liquor_Supply_Chain/server')

from pymongo import MongoClient

client = MongoClient('mongodb://localhost:27017/liquor_supply_chain')
db = client.liquor_supply_chain

print('Connected to MongoDB')
print(f'Sales records: {db.sales_records.count_documents({})}')

# Test aggregation - proper MongoDB syntax with $ prefix
pipeline = [
    {'$match': {'warehouse_id': 'WH-001'}},
    {'$group': {
        '_id': {
            'date': {'$dateToString': {'format': '%Y-%m-%d', 'date': '$sale_date'}},
            'product_code': '$product_code',
            'warehouse_id': '$warehouse_id'
        },
        'total_quantity': {'$sum': '$quantity'},
        'total_amount': {'$sum': '$actual_amount'}
    }},
    {'$sort': {'_id.date': 1}},
    {'$limit': 5}
]

print('Running aggregation...')
result = list(db.sales_records.aggregate(pipeline))
print(f'Aggregation returned {len(result)} records')
for r in result[:3]:
    print(f'  {r["_id"]["date"]} - {r["_id"]["product_code"]} - qty: {r["total_quantity"]}')