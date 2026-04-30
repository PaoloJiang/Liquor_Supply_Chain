"""
策略效果评估脚本
对比"简单平均补货"与"ML+ROP补货"两种策略的表现
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
from typing import List, Dict, Any
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.utils.db import get_db
from app.services.replenishment_service import ReplenishmentService
from app.services.baseline_service import BaselineService


class StrategyEvaluator:
    def __init__(self):
        self.db = get_db()

    def get_historical_sales_data(
        self,
        warehouse_id: str,
        product_code: str,
        days: int = 90
    ) -> pd.DataFrame:
        start_date = datetime.utcnow() - timedelta(days=days)

        sales = list(self.db.sales_records.find({
            'warehouse_id': warehouse_id,
            'product_code': product_code,
            'created_at': {'$gte': start_date},
            'is_active': True
        }).sort('created_at', 1))

        if not sales:
            return pd.DataFrame()

        records = []
        for sale in sales:
            records.append({
                'date': sale.get('created_at', datetime.utcnow()).strftime('%Y-%m-%d'),
                'quantity': sale.get('quantity', 0),
                'warehouse_id': sale.get('warehouse_id'),
                'product_code': sale.get('product_code')
            })

        df = pd.DataFrame(records)
        df['date'] = pd.to_datetime(df['date'])
        return df

    def get_historical_inventory(
        self,
        warehouse_id: str,
        product_code: str,
        date: datetime
    ) -> Dict[str, Any]:
        logs = list(self.db.inventory_logs.find({
            'warehouse_id': warehouse_id,
            'product_code': product_code,
            'created_at': {'$lte': date},
            'is_active': True
        }).sort('created_at', -1).limit(1))

        if logs:
            return logs[0]

        inventory = self.db.inventory.find_one({
            'warehouse_id': warehouse_id,
            'product_code': product_code
        })

        if inventory:
            return {
                'current_stock': inventory.get('current_stock', 0),
                'safety_stock': inventory.get('safety_stock', 0),
                'reorder_point': inventory.get('reorder_point', 0)
            }

        return {'current_stock': 0, 'safety_stock': 0, 'reorder_point': 0}

    def simulate_simple_average_strategy(
        self,
        df: pd.DataFrame,
        avg_window: int = 7
    ) -> Dict[str, Any]:
        if df.empty or len(df) < avg_window:
            return {
                'stockouts': 0,
                'avg_inventory': 0,
                'inventory_turnover': 0,
                'total_cost': 0
            }

        df = df.copy()
        df['rolling_avg'] = df['quantity'].rolling(window=avg_window, min_periods=1).mean()

        total_inventory = 0
        days = len(df)
        stockouts = 0

        for idx, row in df.iterrows():
            predicted_demand = row['rolling_avg']
            actual_demand = row['quantity']

            total_inventory += predicted_demand

            if actual_demand > predicted_demand:
                stockouts += (actual_demand - predicted_demand)

        avg_inventory = total_inventory / days if days > 0 else 0
        total_sales = df['quantity'].sum()
        turnover = total_sales / avg_inventory if avg_inventory > 0 else 0

        return {
            'stockouts': stockouts,
            'avg_inventory': round(avg_inventory, 2),
            'inventory_turnover': round(turnover, 2),
            'total_cost': round(total_inventory * 10, 2)
        }

    def simulate_ml_rop_strategy(
        self,
        warehouse_id: str,
        product_code: str,
        df: pd.DataFrame,
        safety_stock_days: int = 3,
        lead_time_days: int = 7
    ) -> Dict[str, Any]:
        if df.empty:
            return {
                'stockouts': 0,
                'avg_inventory': 0,
                'inventory_turnover': 0,
                'total_cost': 0
            }

        predictions = BaselineService.forecast(
            warehouse_id=warehouse_id,
            product_code=product_code,
            horizon_days=len(df),
            window=7,
            method='ma'
        )

        if 'error' in predictions:
            return {
                'stockouts': 0,
                'avg_inventory': 0,
                'inventory_turnover': 0,
                'total_cost': 0
            }

        predicted_quantities = [f['predicted_quantity'] for f in predictions.get('forecasts', [])]

        if not predicted_quantities:
            return {
                'stockouts': 0,
                'avg_inventory': 0,
                'inventory_turnover': 0,
                'total_cost': 0
            }

        avg_daily_usage = np.mean(predicted_quantities)
        safety_stock = avg_daily_usage * safety_stock_days
        reorder_point = (avg_daily_usage * lead_time_days) + safety_stock

        total_inventory = 0
        days = len(df)
        stockouts = 0
        current_stock = reorder_point

        for idx, row in df.iterrows():
            pred_idx = idx if idx < len(predicted_quantities) else len(predicted_quantities) - 1
            predicted_demand = predicted_quantities[pred_idx]
            actual_demand = row['quantity']

            if current_stock < reorder_point:
                current_stock += (reorder_point - current_stock)

            total_inventory += current_stock

            stock_used = min(current_stock, actual_demand)
            current_stock -= stock_used

            if actual_demand > current_stock:
                stockouts += (actual_demand - current_stock)

        avg_inventory = total_inventory / days if days > 0 else 0
        total_sales = df['quantity'].sum()
        turnover = total_sales / avg_inventory if avg_inventory > 0 else 0

        return {
            'stockouts': stockouts,
            'avg_inventory': round(avg_inventory, 2),
            'inventory_turnover': round(turnover, 2),
            'total_cost': round(total_inventory * 10, 2)
        }

    def evaluate_all_products(
        self,
        warehouse_id: str = None,
        days: int = 90
    ) -> Dict[str, Any]:
        query = {}
        if warehouse_id:
            query['warehouse_id'] = warehouse_id

        inventory_items = list(self.db.inventory.find(query).limit(50))

        results = []
        simple_wins = 0
        ml_wins = 0

        for item in inventory_items:
            wh_id = item.get('warehouse_id')
            prod_code = item.get('product_code')

            if not wh_id or not prod_code:
                continue

            df = self.get_historical_sales_data(wh_id, prod_code, days)

            if df.empty or len(df) < 14:
                continue

            simple_metrics = self.simulate_simple_average_strategy(df)
            ml_metrics = self.simulate_ml_rop_strategy(wh_id, prod_code, df)

            results.append({
                'warehouse_id': wh_id,
                'product_code': prod_code,
                'simple': simple_metrics,
                'ml_rop': ml_metrics
            })

            if simple_metrics['stockouts'] < ml_metrics['stockouts']:
                simple_wins += 1
            else:
                ml_wins += 1

        return {
            'evaluation_date': datetime.utcnow().isoformat(),
            'warehouse_id': warehouse_id,
            'days': days,
            'total_products_evaluated': len(results),
            'simple_strategy_wins': simple_wins,
            'ml_strategy_wins': ml_wins,
            'details': results
        }

    def generate_comparison_report(self, evaluation: Dict[str, Any]) -> pd.DataFrame:
        if not evaluation.get('details'):
            return pd.DataFrame()

        records = []
        for detail in evaluation['details']:
            records.append({
                'Warehouse': detail['warehouse_id'],
                'Product': detail['product_code'],
                'Simple_Stockouts': detail['simple']['stockouts'],
                'Simple_AvgInventory': detail['simple']['avg_inventory'],
                'Simple_Turnover': detail['simple']['inventory_turnover'],
                'ML_Stockouts': detail['ml_rop']['stockouts'],
                'ML_AvgInventory': detail['ml_rop']['avg_inventory'],
                'ML_Turnover': detail['ml_rop']['inventory_turnover'],
                'Stockout_Improvement': detail['simple']['stockouts'] - detail['ml_rop']['stockouts'],
                'Turnover_Improvement': detail['ml_rop']['inventory_turnover'] - detail['simple']['inventory_turnover']
            })

        return pd.DataFrame(records)

    def save_report_csv(self, evaluation: Dict[str, Any], filepath: str):
        df = self.generate_comparison_report(evaluation)
        if not df.empty:
            df.to_csv(filepath, index=False)
            print(f'Report saved to: {filepath}')
        else:
            print('No data to save')

    def plot_comparison_chart(self, evaluation: Dict[str, Any], save_path: str = None):
        df = self.generate_comparison_report(evaluation)
        if df.empty:
            print('No data to plot')
            return

        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle('Strategy Comparison: Simple Average vs ML+ROP', fontsize=14, fontweight='bold')

        axes[0, 0].bar(['Simple', 'ML+ROP'],
                       [evaluation['simple_strategy_wins'], evaluation['ml_strategy_wins']],
                       color=['#3498db', '#e74c3c'])
        axes[0, 0].set_title('Strategy Wins Count')
        axes[0, 0].set_ylabel('Number of Products')

        axes[0, 1].bar(['Simple', 'ML+ROP'],
                       [df['Simple_AvgInventory'].mean(), df['ML_AvgInventory'].mean()],
                       color=['#3498db', '#e74c3c'])
        axes[0, 1].set_title('Average Inventory Level')
        axes[0, 1].set_ylabel('Units')

        axes[1, 0].bar(['Simple', 'ML+ROP'],
                       [df['Simple_Stockouts'].sum(), df['ML_Stockouts'].sum()],
                       color=['#3498db', '#e74c3c'])
        axes[1, 0].set_title('Total Stockouts')
        axes[1, 0].set_ylabel('Units')

        axes[1, 1].bar(['Simple', 'ML+ROP'],
                       [df['Simple_Turnover'].mean(), df['ML_Turnover'].mean()],
                       color=['#3498db', '#e74c3c'])
        axes[1, 1].set_title('Average Inventory Turnover')
        axes[1, 1].set_ylabel('Turns')

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f'Chart saved to: {save_path}')
        else:
            plt.show()

        plt.close()


def main():
    evaluator = StrategyEvaluator()

    print('='*60)
    print('Strategy Evaluation: Simple Average vs ML+ROP')
    print('='*60)

    print('\nEvaluating all products...')
    evaluation = evaluator.evaluate_all_products(days=90)

    print(f'\nEvaluation Date: {evaluation["evaluation_date"]}')
    print(f'Total Products Evaluated: {evaluation["total_products_evaluated"]}')
    print(f'\nSimple Strategy Wins: {evaluation["simple_strategy_wins"]}')
    print(f'ML+ROP Strategy Wins: {evaluation["ml_strategy_wins"]}')

    df = evaluator.generate_comparison_report(evaluation)
    if not df.empty:
        print('\n--- Summary Metrics ---')
        print(f'Average Inventory Reduction: {(df["Simple_AvgInventory"].mean() - df["ML_AvgInventory"].mean()):.2f} units')
        print(f'Stockout Reduction: {(df["Simple_Stockouts"].sum() - df["ML_Stockouts"].sum()):.0f} units')
        print(f'Turnover Improvement: {(df["ML_Turnover"].mean() - df["Simple_Turnover"].mean()):.2f} turns')

    output_dir = os.path.join(os.path.dirname(__file__), '..', 'output')
    os.makedirs(output_dir, exist_ok=True)

    csv_path = os.path.join(output_dir, f'strategy_evaluation_{datetime.utcnow().strftime("%Y%m%d")}.csv')
    evaluator.save_report_csv(evaluation, csv_path)

    chart_path = os.path.join(output_dir, f'strategy_comparison_{datetime.utcnow().strftime("%Y%m%d")}.png')
    evaluator.plot_comparison_chart(evaluation, chart_path)

    print('\nEvaluation complete!')


if __name__ == '__main__':
    main()
