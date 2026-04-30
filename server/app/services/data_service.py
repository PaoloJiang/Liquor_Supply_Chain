import pandas as pd
from datetime import datetime
from app.models.product import Product
from app.models.inventory_log import InventoryLog
from app.models.sales_record import SalesRecord
from app.utils.db import get_db

class DataService:
    # 默认成本比率（成本价 = 售价 * 0.6）
    DEFAULT_COST_RATIO = 0.6
    # 默认仓库和店铺ID
    DEFAULT_WAREHOUSE_ID = 'WH-001'
    DEFAULT_STORE_ID = 'STORE-001'
    @staticmethod
    def clean_product_data(df):
        column_mapping = {
            'ITEM CODE': 'product_code',
            'ITEM DESCRIPTION': 'name',
            'ITEM TYPE': 'category',
            'SUPPLIER': 'brand',
            'RETAIL SALES': 'unit_price'
        }

        df = df.rename(columns=column_mapping)

        if 'product_code' not in df.columns or 'name' not in df.columns:
            provided_cols = list(df.columns)
            raise ValueError(f'Missing required columns after mapping: product_code, name. Provided columns: {provided_cols}')

        df = df.fillna('')
        df['unit_price'] = pd.to_numeric(df.get('unit_price', 0), errors='coerce').fillna(0)
        df['cost_price'] = df['unit_price'] * DataService.DEFAULT_COST_RATIO

        df = df.drop_duplicates(subset=['product_code'], keep='first')

        result = []
        for _, row in df.iterrows():
            item = {
                'product_code': str(row['product_code']),
                'name': str(row['name']),
                'category': str(row.get('category', '其他')),
                'brand': str(row.get('brand', '未知')),
                'origin': '未知',
                'alcohol_content': 0,
                'specification': '',
                'unit_price': float(row['unit_price']),
                'cost_price': float(row['cost_price']),
                'supplier': str(row.get('brand', '未知')),
                'description': '',
                'image_url': '',
                'name_en': ''
            }
            result.append(item)

        return result

    @staticmethod
    def clean_sales_data(df):
        column_mapping = {
            'ITEM CODE': 'product_code',
            'YEAR': 'year',
            'MONTH': 'month',
            'RETAIL SALES': 'retail_sales',
            'RETAIL TRANSFERS': 'retail_transfers',
            'WAREHOUSE SALES': 'warehouse_sales'
        }

        df = df.rename(columns=column_mapping)

        if 'product_code' not in df.columns:
            provided_cols = list(df.columns)
            raise ValueError(f'Missing required columns after mapping: product_code. Provided columns: {provided_cols}')

        df = df.fillna('')
        df['quantity'] = pd.to_numeric(df.get('retail_sales', df.get('warehouse_sales', 0)), errors='coerce').fillna(0)
        df['unit_price'] = 0
        df['total_amount'] = df['quantity']
        df['actual_amount'] = df['total_amount']
        df['discount'] = 0

        if 'year' in df.columns and 'month' in df.columns:
            try:
                df['sale_date'] = pd.to_datetime(df['year'].astype(str) + '-' + df['month'].astype(str) + '-01', errors='coerce')
            except:
                df['sale_date'] = datetime.utcnow()
        else:
            df['sale_date'] = datetime.utcnow()

        df = df.drop_duplicates(subset=['product_code', 'year', 'month'], keep='first')

        return df

    @staticmethod
    def import_products_from_csv(file_path):
        df = pd.read_csv(file_path)
        cleaned_data = DataService.clean_product_data(df)

        # 批量获取已存在的产品以避免 N+1 查询
        product_codes = [item['product_code'] for item in cleaned_data]
        db = get_db()
        existing_products = list(db.products.find({'product_code': {'$in': product_codes}}))
        existing_map = {p['product_code']: p for p in existing_products}

        imported_count = 0
        for item in cleaned_data:
            existing = existing_map.get(item['product_code'])
            if existing:
                Product.update(existing['_id'], item)
            else:
                Product.create(**item)
            imported_count += 1

        return {'imported': imported_count, 'total': len(cleaned_data)}

    @staticmethod
    def import_sales_from_csv(file_path):
        df = pd.read_csv(file_path)
        df = DataService.clean_sales_data(df)

        db = get_db()
        now = datetime.utcnow()

        # 批量获取已存在的产品以避免 N+1 查询
        product_codes = [str(row['product_code']) for _, row in df.iterrows()]
        existing_products = list(db.products.find({'product_code': {'$in': product_codes}}))
        product_map = {p['product_code']: p for p in existing_products}

        imported_count = 0
        batch_size = 1000
        batch = []

        for _, row in df.iterrows():
            product = product_map.get(str(row['product_code']))
            if product:
                sale_record = {
                    'sale_type': 'retail',
                    'product_id': str(product['_id']),
                    'product_code': str(row['product_code']),
                    'product_name': product.get('name', str(row['product_code'])),
                    'warehouse_id': DataService.DEFAULT_WAREHOUSE_ID,
                    'store_id': DataService.DEFAULT_STORE_ID,
                    'store_name': 'System Import',
                    'quantity': float(row['quantity']),
                    'unit_price': float(row['unit_price']),
                    'total_amount': float(row['total_amount']),
                    'discount': float(row['discount']),
                    'actual_amount': float(row['actual_amount']),
                    'payment_method': 'cash',
                    'customer_type': 'regular',
                    'salesperson_id': None,
                    'salesperson_name': 'System Import',
                    'sale_date': row['sale_date'] if pd.notna(row['sale_date']) else now,
                    'created_at': now,
                    'updated_at': now
                }
                batch.append(sale_record)
                imported_count += 1

                if len(batch) >= batch_size:
                    db.sales_records.insert_many(batch)
                    batch = []

        if batch:
            db.sales_records.insert_many(batch)

        return {'imported': imported_count, 'total': len(df)}
