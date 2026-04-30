"""
清理零售记录中的重复数据
基于 product_code, sale_date, quantity, unit_price 判断重复
保留每组重复数据的第一条记录，删除其余记录
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pymongo import MongoClient
from app.config import Config


def get_db():
    """直接获取数据库连接"""
    client = MongoClient(Config.MONGO_URI)
    return client.get_database()


def find_and_delete_duplicates():
    """查找并删除重复记录"""
    db = get_db()

    pipeline = [
        {
            '$group': {
                '_id': {
                    'product_code': '$product_code',
                    'sale_date': '$sale_date',
                    'quantity': '$quantity',
                    'unit_price': '$unit_price'
                },
                'count': {'$sum': 1},
                'ids': {'$push': '$_id'}
            }
        },
        {'$match': {'count': {'$gt': 1}}}
    ]

    duplicates = list(db.sales_records.aggregate(pipeline))

    if not duplicates:
        print("未发现重复记录")
        return 0

    total_deleted = 0
    total_records = sum(d['count'] for d in duplicates)

    print(f"发现 {len(duplicates)} 组重复记录")
    print(f"涉及总记录数: {total_records}")

    for dup in duplicates:
        ids = dup['ids']
        delete_ids = ids[1:]

        result = db.sales_records.delete_many({'_id': {'$in': delete_ids}})
        total_deleted += result.deleted_count

        print(f"已删除 {len(delete_ids)} 条重复记录 (product={dup['_id']['product_code']})")

    return total_deleted


def main():
    print("=" * 60)
    print("零售记录重复数据清理工具")
    print("=" * 60)

    print("\n开始清理重复记录...")
    deleted = find_and_delete_duplicates()
    print(f"\n清理完成，共删除 {deleted} 条重复记录")

    print("=" * 60)


if __name__ == '__main__':
    main()
