import os
import csv
from datetime import datetime
from flask import send_file
import pandas as pd
from io import BytesIO, StringIO
from app.models.product import Product
from app.models.sales_record import SalesRecord
from app.models.inventory_log import InventoryLog
from app.models.forecast import Forecast
from app.services.data_service import DataService

class ExportService:
    @staticmethod
    def export_products_csv():
        products = Product.find_all(skip=0, limit=10000)
        output = StringIO()
        if not products:
            return None

        fieldnames = [
            'product_code', 'name', 'name_en', 'category', 'brand',
            'origin', 'alcohol_content', 'specification', 'unit_price',
            'cost_price', 'supplier', 'description', 'is_active'
        ]

        writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction='ignore')
        writer.writeheader()
        for product in products:
            row = {k: product.get(k, '') for k in fieldnames}
            writer.writerow(row)

        output.seek(0)
        return output.getvalue()

    @staticmethod
    def export_sales_csv(start_date=None, end_date=None):
        sales = SalesRecord.find_all(
            skip=0, limit=10000,
            start_date=start_date, end_date=end_date
        )
        output = StringIO()
        if not sales:
            return None

        fieldnames = [
            'product_code', 'product_name', 'store_name', 'quantity',
            'unit_price', 'total_amount', 'discount', 'actual_amount',
            'payment_method', 'customer_type', 'sale_date'
        ]

        writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction='ignore')
        writer.writeheader()
        for sale in sales:
            row = {k: sale.get(k, '') for k in fieldnames}
            if isinstance(sale.get('sale_date'), datetime):
                row['sale_date'] = sale['sale_date'].isoformat()
            writer.writerow(row)

        output.seek(0)
        return output.getvalue()

    @staticmethod
    def export_inventory_csv():
        logs = InventoryLog.find_all(skip=0, limit=10000)
        output = StringIO()
        if not logs:
            return None

        fieldnames = [
            'log_type', 'product_code', 'warehouse_name', 'quantity',
            'unit_cost', 'total_amount', 'reference_no', 'batch_no',
            'operator_name', 'created_at'
        ]

        writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction='ignore')
        writer.writeheader()
        for log in logs:
            row = {k: log.get(k, '') for k in fieldnames}
            if isinstance(log.get('created_at'), datetime):
                row['created_at'] = log['created_at'].isoformat()
            writer.writerow(row)

        output.seek(0)
        return output.getvalue()

    @staticmethod
    def export_forecasts_csv():
        forecasts = Forecast.find_all(skip=0, limit=10000)
        output = StringIO()
        if not forecasts:
            return None

        fieldnames = [
            'product_code', 'product_name', 'forecast_period', 'model_type',
            'predicted_quantity', 'predicted_amount', 'confidence',
            'historical_avg', 'trend', 'safety_stock', 'reorder_point',
            'recommended_order_qty', 'status', 'created_at'
        ]

        writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction='ignore')
        writer.writeheader()
        for forecast in forecasts:
            row = {k: forecast.get(k, '') for k in fieldnames}
            if isinstance(forecast.get('created_at'), datetime):
                row['created_at'] = forecast['created_at'].isoformat()
            writer.writerow(row)

        output.seek(0)
        return output.getvalue()

    @staticmethod
    def export_to_excel(data_type='products'):
        if data_type == 'products':
            data = Product.find_all(skip=0, limit=10000)
        elif data_type == 'sales':
            data = SalesRecord.find_all(skip=0, limit=10000)
        elif data_type == 'inventory':
            data = InventoryLog.find_all(skip=0, limit=10000)
        elif data_type == 'forecasts':
            data = Forecast.find_all(skip=0, limit=10000)
        else:
            return None

        if not data:
            return None

        df = pd.DataFrame(data)
        for col in df.columns:
            if isinstance(df[col].iloc[0] if len(df) > 0 else None, datetime):
                df[col] = df[col].astype(str)

        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name=data_type, index=False)

        output.seek(0)
        return output.getvalue()
