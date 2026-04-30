from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from app.utils.db import get_db
import numpy as np


class TrendService:
    """销售趋势数据服务"""

    @staticmethod
    def get_sales_trend(
        period: str = 'day',
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        warehouse_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        获取销售趋势数据

        Args:
            period: 时间粒度 (day/month/year)
            start_date: 开始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)
            warehouse_id: 仓库ID (可选)

        Returns:
            包含 dates 和 sales 数组的字典
        """
        import logging
        logger = logging.getLogger(__name__)

        db = get_db()

        # 构建日期格式化字符串
        if period == 'year':
            date_format = '%Y'
        elif period == 'month':
            date_format = '%Y-%m'
        else:  # day
            date_format = '%Y-%m-%d'

        # 设置默认日期范围
        if not end_date:
            end_dt = datetime.utcnow()
        else:
            end_dt = datetime.fromisoformat(end_date)

        if not start_date:
            # 根据时间粒度设置默认日期范围
            if period == 'year':
                # 本年：从1月1日开始
                start_dt = datetime(end_dt.year, 1, 1)
            elif period == 'month':
                # 本月：从月初开始
                start_dt = datetime(end_dt.year, end_dt.month, 1)
            else:
                # 默认查询最近90天
                start_dt = end_dt - timedelta(days=90)
        else:
            start_dt = datetime.fromisoformat(start_date)

        logger.info(f"[TrendService] period={period}, date_format={date_format}, start_dt={start_dt}, end_dt={end_dt}")

        # 构建查询条件
        query = {
            'sale_date': {
                '$gte': start_dt,
                '$lte': end_dt
            }
        }

        if warehouse_id:
            query['warehouse_id'] = warehouse_id

        # MongoDB 聚合管道
        pipeline = [
            {'$match': query},
            {
                '$group': {
                    '_id': {
                        'date': {
                            '$dateToString': {
                                'format': date_format,
                                'date': '$sale_date'
                            }
                        }
                    },
                    'total_quantity': {'$sum': '$quantity'},
                    'total_amount': {'$sum': '$actual_amount'},
                    'order_count': {'$sum': 1}
                }
            },
            {'$sort': {'_id.date': 1}},
            {
                '$project': {
                    '_id': 0,
                    'period': '$_id.date',
                    'quantity': '$total_quantity',
                    'amount': '$total_amount',
                    'order_count': '$order_count'
                }
            }
        ]

        result = list(db.sales_records.aggregate(pipeline))

        logger.info(f"[TrendService] aggregation result count: {len(result)}, items: {result}")

        # 转换为前端期望的格式
        dates = [item['period'] for item in result]
        sales = [item['quantity'] for item in result]
        amounts = [item['amount'] for item in result]

        return {
            'dates': dates,
            'sales': sales,
            'amounts': amounts,
            'period': period,
            'total_records': len(result)
        }

    @staticmethod
    def get_sales_forecast(
        period: str = 'day',
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        warehouse_id: Optional[str] = None,
        forecast_days: int = 7
    ) -> Dict[str, Any]:
        """
        获取未来预测数据，基于历史趋势的简单预测

        Args:
            period: 时间粒度 (day/month/year)
            start_date: 开始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)
            warehouse_id: 仓库ID (可选)
            forecast_days: 预测天数 (默认7天)

        Returns:
            包含预测数据的字典
        """
        import logging
        logger = logging.getLogger(__name__)

        db = get_db()

        # 获取历史数据用于计算趋势
        historical = TrendService.get_sales_trend(
            period=period,
            start_date=start_date,
            end_date=end_date,
            warehouse_id=warehouse_id
        )

        historical_dates = historical.get('dates', [])
        historical_sales = historical.get('sales', [])
        historical_amounts = historical.get('amounts', [])

        if not historical_sales:
            return {
                'dates': [],
                'sales': [],
                'amounts': [],
                'period': period,
                'forecast_days': forecast_days,
                'is_forecast': True
            }

        # 使用简单的移动平均 + 趋势外推进行预测
        # 计算最近 N 天的平均值和趋势
        n = min(len(historical_sales), 7)  # 使用最近7天或全部数据
        recent_sales = historical_sales[-n:] if n > 0 else [0]
        recent_amounts = historical_amounts[-n:] if n > 0 else [0]

        # 平均值
        avg_sales = np.mean(recent_sales)
        avg_amounts = np.mean(recent_amounts)

        # 计算趋势 (线性回归斜率)
        if len(recent_sales) >= 2:
            x = np.arange(len(recent_sales))
            sales_slope = np.polyfit(x, recent_sales, 1)[0] if len(recent_sales) > 1 else 0
            amount_slope = np.polyfit(x, recent_amounts, 1)[0] if len(recent_amounts) > 1 else 0
        else:
            sales_slope = 0
            amount_slope = 0

        # 生成预测日期
        last_date_str = historical_dates[-1] if historical_dates else datetime.utcnow().strftime('%Y-%m-%d')
        try:
            last_date = datetime.fromisoformat(last_date_str)
        except:
            last_date = datetime.utcnow()

        forecast_dates = []
        forecast_sales = []
        forecast_amounts = []

        for i in range(1, forecast_days + 1):
            if period == 'year':
                forecast_date = last_date + timedelta(days=365 * i)
                forecast_dates.append(forecast_date.strftime('%Y'))
            elif period == 'month':
                # 按月递增
                month = last_date.month + i
                year = last_date.year + (month - 1) // 12
                month = (month - 1) % 12 + 1
                forecast_date = datetime(year, month, 1)
                forecast_dates.append(forecast_date.strftime('%Y-%m'))
            else:  # day
                forecast_date = last_date + timedelta(days=i)
                forecast_dates.append(forecast_date.strftime('%Y-%m-%d'))

            # 预测值 = 平均值 + 趋势 * i
            pred_sales = max(0, avg_sales + sales_slope * i)
            pred_amounts = max(0, avg_amounts + amount_slope * i)
            forecast_sales.append(round(pred_sales, 2))
            forecast_amounts.append(round(pred_amounts, 2))

        logger.info(f"[TrendService] Generated {len(forecast_dates)} forecast points")

        return {
            'dates': forecast_dates,
            'sales': forecast_sales,
            'amounts': forecast_amounts,
            'period': period,
            'forecast_days': forecast_days,
            'is_forecast': True
        }

    @staticmethod
    def get_sales_trend_by_product(
        product_code: str,
        period: str = 'day',
        days: int = 30
    ) -> Dict[str, Any]:
        """
        获取单个商品的销售趋势

        Args:
            product_code: 商品编码
            period: 时间粒度
            days: 天数

        Returns:
            商品销售趋势数据
        """
        db = get_db()

        if period == 'year':
            date_format = '%Y'
        elif period == 'month':
            date_format = '%Y-%m'
        else:
            date_format = '%Y-%m-%d'

        start_dt = datetime.utcnow() - timedelta(days=days)

        pipeline = [
            {
                '$match': {
                    'product_code': product_code,
                    'sale_date': {'$gte': start_dt}
                }
            },
            {
                '$group': {
                    '_id': {
                        'date': {
                            '$dateToString': {
                                'format': date_format,
                                'date': '$sale_date'
                            }
                        }
                    },
                    'total_quantity': {'$sum': '$quantity'},
                    'total_amount': {'$sum': '$actual_amount'}
                }
            },
            {'$sort': {'_id.date': 1}},
            {
                '$project': {
                    '_id': 0,
                    'period': '$_id.date',
                    'quantity': '$total_quantity',
                    'amount': '$total_amount'
                }
            }
        ]

        result = list(db.sales_records.aggregate(pipeline))

        return {
            'product_code': product_code,
            'period': period,
            'dates': [item['period'] for item in result],
            'sales': [item['quantity'] for item in result],
            'amounts': [item['amount'] for item in result]
        }
