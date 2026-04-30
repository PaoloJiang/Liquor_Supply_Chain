# -*- coding: utf-8 -*-
"""
日期处理工具函数

提供标准化的日期解析和格式化功能，支持多种日期格式。

主要功能:
    - parse_date: 解析日期字符串
    - parse_date_range: 解析日期范围
    - format_date: 格式化日期
    - get_date_range_by_period: 根据周期获取日期范围

使用示例:
    # 解析日期
    date = parse_date('2024-01-15')

    # 解析日期范围
    start, end = parse_date_range('2024-01-01', '2024-01-31')

    # 格式化日期
    formatted = format_date(date, '%Y年%m月%d日')

    # 获取本月日期范围
    start, end = get_date_range_by_period('month')

作者: Liquor Supply Chain Team
创建日期: 2026-04-02
"""

from datetime import datetime, timedelta, date
from typing import Optional, Tuple, Union
import re


def parse_date(
    date_string: Union[str, datetime, None],
    default: Optional[datetime] = None
) -> Optional[datetime]:
    """
    解析日期字符串

    支持多种日期格式的解析:
    - ISO格式: 2024-01-15, 2024-01-15T10:30:00
    - 中文格式: 2024年01月15日, 2024/01/15
    - 美式格式: 01/15/2024, 1/15/24
    - 欧式格式: 15/01/2024, 15.01.2024
    - 时间戳: 1704067200, 1704067200000

    Args:
        date_string: 日期字符串、datetime对象或None
        default: 解析失败时的默认值

    Returns:
        datetime对象或默认值

    示例:
        parse_date('2024-01-15')  # datetime(2024, 1, 15)
        parse_date('2024年01月15日')  # datetime(2024, 1, 15)
        parse_date('1704067200')  # datetime(2024, 1, 1, 8:00:00)
    """
    if date_string is None:
        return default

    # 如果已经是datetime对象
    if isinstance(date_string, datetime):
        return date_string

    # 如果是date对象，转换为datetime
    if isinstance(date_string, date):
        return datetime.combine(date_string, datetime.min.time())

    # 如果是数字，尝试作为时间戳解析
    if isinstance(date_string, (int, float)):
        try:
            timestamp = date_string
            # 毫秒级时间戳转换
            if timestamp > 1e10:
                timestamp = timestamp / 1000
            return datetime.fromtimestamp(timestamp)
        except (ValueError, OSError):
            return default

    # 如果是字符串，清理并解析
    if isinstance(date_string, str):
        date_string = date_string.strip()

        # 空字符串
        if not date_string:
            return default

        # 尝试解析时间戳
        if date_string.isdigit():
            try:
                timestamp = int(date_string)
                if timestamp > 1e10:
                    timestamp = timestamp / 1000
                return datetime.fromtimestamp(timestamp)
            except (ValueError, OSError):
                pass

        # 尝试多种格式
        formats = [
            # ISO格式
            '%Y-%m-%d',
            '%Y-%m-%dT%H:%M:%S',
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%d %H:%M:%S.%f',
            # 中文格式
            '%Y年%m月%d日',
            '%Y年%m月%d日 %H时%M分%S秒',
            # 斜杠格式
            '%Y/%m/%d',
            '%Y/%m/%d %H:%M:%S',
            # 点格式
            '%Y.%m.%d',
            # 美式格式
            '%m/%d/%Y',
            '%m/%d/%y',
            '%m/%d/%Y %H:%M:%S',
            # 欧式格式
            '%d/%m/%Y',
            '%d.%m.%Y',
        ]

        for fmt in formats:
            try:
                return datetime.strptime(date_string, fmt)
            except ValueError:
                continue

        # 使用正则表达式处理特殊格式
        # 处理中文年月日时分秒
        pattern1 = r'(\d{4})年(\d{1,2})月(\d{1,2})日'
        match = re.search(pattern1, date_string)
        if match:
            year, month, day = map(int, match.groups())
            return datetime(year, month, day)

        # 处理 "today", "yesterday", "tomorrow" 等关键字
        date_string_lower = date_string.lower()
        if date_string_lower == 'today':
            return datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        elif date_string_lower == 'yesterday':
            return (datetime.now() - timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        elif date_string_lower == 'tomorrow':
            return (datetime.now() + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)

    return default


def parse_date_range(
    start_date_str: Optional[str] = None,
    end_date_str: Optional[str] = None,
    default_today: bool = True,
    default_days: int = 30
) -> Tuple[Optional[datetime], Optional[datetime]]:
    """
    解析日期范围

    解析开始和结束日期字符串，支持灵活的默认值设置。

    Args:
        start_date_str: 开始日期字符串
        end_date_str: 结束日期字符串
        default_today: 是否将默认结束日期设为今天
        default_days: 如果只提供了结束日期，默认向前天数

    Returns:
        tuple: (start_date, end_date)

    示例:
        # 解析具体日期范围
        start, end = parse_date_range('2024-01-01', '2024-01-31')

        # 只提供结束日期，向前推30天
        start, end = parse_date_range(end_date_str='2024-01-31')

        # 使用默认值
        start, end = parse_date_range()
        # 如果今天是2024-01-15，返回 (2023-12-16, 2024-01-15)
    """
    end_date = parse_date(end_date_str)

    # 如果没有提供开始日期
    if not start_date_str:
        if end_date and default_today:
            start_date = end_date - timedelta(days=default_days)
        else:
            start_date = datetime.now() - timedelta(days=default_days)
    else:
        start_date = parse_date(start_date_str)

    # 如果结束日期为空，使用今天或开始日期 + 默认天数
    if not end_date:
        if start_date and default_today:
            end_date = datetime.now()
        else:
            end_date = start_date + timedelta(days=default_days) if start_date else datetime.now()

    # 如果开始日期为空
    if not start_date:
        if end_date:
            start_date = end_date - timedelta(days=default_days)
        else:
            start_date = datetime.now() - timedelta(days=default_days)
            end_date = datetime.now()

    return start_date, end_date


def format_date(
    dt: Union[datetime, date, str, None],
    format_str: str = '%Y-%m-%d'
) -> Optional[str]:
    """
    格式化日期

    将datetime对象格式化为指定格式的字符串。

    Args:
        dt: datetime对象、date对象、日期字符串或None
        format_str: 格式化字符串，默认 '%Y-%m-%d'

    Returns:
        格式化后的日期字符串或None

    支持的格式说明:
        %Y: 四位年份 (2024)
        %m: 两位月份 (01-12)
        %d: 两位日期 (01-31)
        %H: 24小时制小时 (00-23)
        %M: 分钟 (00-59)
        %S: 秒数 (00-59)

    示例:
        format_date(datetime(2024, 1, 15))  # '2024-01-15'
        format_date(datetime(2024, 1, 15), '%Y年%m月%d日')  # '2024年01月15日'
        format_date('2024-01-15')  # '2024-01-15'
    """
    if dt is None:
        return None

    # 如果是字符串，先解析
    if isinstance(dt, str):
        dt = parse_date(dt)
        if dt is None:
            return None

    # 如果是date对象，转换为datetime
    if isinstance(dt, date) and not isinstance(dt, datetime):
        dt = datetime.combine(dt, datetime.min.time())

    if not isinstance(dt, datetime):
        return None

    try:
        return dt.strftime(format_str)
    except (ValueError, TypeError):
        return None


def get_date_range_by_period(period: str = 'month') -> Tuple[datetime, datetime]:
    """
    根据周期获取日期范围

    获取从周期开始到当前时刻的日期范围。

    Args:
        period: 周期类型
            - 'day': 今天
            - 'week': 本周 (周一到今天)
            - 'month': 本月
            - 'quarter': 本季度
            - 'year': 今年
            - 'last_day': 昨天
            - 'last_week': 上周
            - 'last_month': 上月
            - 'last_quarter': 上季度
            - 'last_year': 去年

    Returns:
        tuple: (start_date, end_date)

    示例:
        # 获取本月范围
        start, end = get_date_range_by_period('month')

        # 获取上周范围
        start, end = get_date_range_by_period('last_week')
    """
    now = datetime.now()

    if period == 'day':
        # 今天
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        return start, now

    elif period == 'week':
        # 本周 (周一到今天)
        start = now - timedelta(days=now.weekday())
        start = start.replace(hour=0, minute=0, second=0, microsecond=0)
        return start, now

    elif period == 'month':
        # 本月
        start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        return start, now

    elif period == 'quarter':
        # 本季度
        quarter = (now.month - 1) // 3
        start_month = quarter * 3 + 1
        start = now.replace(month=start_month, day=1, hour=0, minute=0, second=0, microsecond=0)
        return start, now

    elif period == 'year':
        # 今年
        start = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
        return start, now

    elif period == 'last_day':
        # 昨天
        yesterday = now - timedelta(days=1)
        start = yesterday.replace(hour=0, minute=0, second=0, microsecond=0)
        end = yesterday.replace(hour=23, minute=59, second=59, microsecond=999999)
        return start, end

    elif period == 'last_week':
        # 上周
        days_since_monday = now.weekday()
        last_week_monday = now - timedelta(days=days_since_monday + 7)
        start = last_week_monday.replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(days=6, hours=23, minutes=59, seconds=59)
        return start, end

    elif period == 'last_month':
        # 上月
        first_day_this_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        last_day_last_month = first_day_this_month - timedelta(days=1)
        start = last_day_last_month.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        return start, last_day_last_month

    elif period == 'last_quarter':
        # 上季度
        current_quarter = (now.month - 1) // 3
        if current_quarter == 0:
            # 如果是Q1，上季度是去年Q4
            last_quarter_start = now.replace(year=now.year - 1, month=10, day=1, hour=0, minute=0, second=0, microsecond=0)
            last_quarter_end = now.replace(year=now.year - 1, month=12, day=31, hour=23, minute=59, second=59, microsecond=999999)
        else:
            last_quarter_start_month = (current_quarter - 1) * 3 + 1
            last_quarter_start = now.replace(month=last_quarter_start_month, day=1, hour=0, minute=0, second=0, microsecond=0)
            last_quarter_end = now.replace(month=last_quarter_start_month + 3, day=1, hour=0, minute=0, second=0, microsecond=0) - timedelta(seconds=1)
        return last_quarter_start, last_quarter_end

    elif period == 'last_year':
        # 去年
        start = now.replace(year=now.year - 1, month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
        end = now.replace(year=now.year - 1, month=12, day=31, hour=23, minute=59, second=59, microsecond=999999)
        return start, end

    else:
        # 默认返回最近30天
        return now - timedelta(days=30), now


def is_valid_date(date_string: str) -> bool:
    """
    检查日期字符串是否有效

    Args:
        date_string: 日期字符串

    Returns:
        bool: 是否是有效日期

    示例:
        is_valid_date('2024-01-15')  # True
        is_valid_date('2024-13-01')  # False
        is_valid_date('not a date')  # False
    """
    return parse_date(date_string) is not None


def get_month_range(year: int, month: int) -> Tuple[datetime, datetime]:
    """
    获取指定月份的日期范围

    Args:
        year: 年份
        month: 月份 (1-12)

    Returns:
        tuple: (start_date, end_date)

    示例:
        start, end = get_month_range(2024, 1)
        # start = datetime(2024, 1, 1, 0, 0, 0)
        # end = datetime(2024, 1, 31, 23, 59, 59)
    """
    start = datetime(year, month, 1, 0, 0, 0)

    # 计算月份的最后一天
    if month == 12:
        end_year = year + 1
        end_month = 1
    else:
        end_year = year
        end_month = month + 1

    end = datetime(end_year, end_month, 1, 0, 0, 0) - timedelta(seconds=1)

    return start, end


def get_week_range(year: int, week: int) -> Tuple[datetime, datetime]:
    """
    获取指定周的日期范围

    Args:
        year: 年份
        week: 周数 (1-53)

    Returns:
        tuple: (start_date, end_date)

    示例:
        start, end = get_week_range(2024, 1)
        # 返回2024年第1周的周一和周日
    """
    # 计算该年的第一天是星期几
    jan_1 = datetime(year, 1, 1)
    days_to_monday = jan_1.weekday()

    # 计算第一周的开始日期
    first_monday = jan_1 - timedelta(days=days_to_monday)

    # 计算指定周的开始日期
    start = first_monday + timedelta(weeks=week - 1)
    end = start + timedelta(days=6, hours=23, minutes=59, seconds=59)

    return start, end


def parse_quarter(quarter_str: str) -> Tuple[int, int]:
    """
    解析季度字符串

    Args:
        quarter_str: 季度字符串，如 '2024Q1', '2024-Q1', 'Q1', '1'

    Returns:
        tuple: (year, quarter_number)

    示例:
        year, quarter = parse_quarter('2024Q1')  # (2024, 1)
        year, quarter = parse_quarter('Q2')  # (当前年份, 2)
    """
    now = datetime.now()

    # 清理字符串
    quarter_str = quarter_str.upper().strip()

    # 提取年份和季度
    patterns = [
        r'(\d{4})[Qq](\d)',  # 2024Q1
        r'(\d{4})-Q(\d)',   # 2024-Q1
        r'[Qq](\d)',        # Q1
    ]

    for pattern in patterns:
        match = re.search(pattern, quarter_str)
        if match:
            if len(match.groups()) == 2:
                year = int(match.group(1))
                quarter = int(match.group(2))
            else:
                year = now.year
                quarter = int(match.group(1))
            return year, quarter

    # 默认返回当前季度
    current_quarter = (now.month - 1) // 3 + 1
    return now.year, current_quarter
