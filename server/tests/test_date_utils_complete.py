"""
Complete tests for date utilities
"""
import pytest
from datetime import datetime, timedelta
from app.utils.date_utils import (
    parse_date,
    parse_date_range,
    format_date,
    get_date_range_by_period,
    is_valid_date,
    get_month_range,
    get_week_range,
    parse_quarter
)


class TestParseDate:
    """Test parse_date function."""

    def test_parse_iso_format(self):
        """Test ISO format dates."""
        result = parse_date('2024-01-15')
        assert result.year == 2024
        assert result.month == 1
        assert result.day == 15

    def test_parse_iso_with_time(self):
        """Test ISO format with time."""
        result = parse_date('2024-01-15T10:30:00')
        assert result.year == 2024
        assert result.month == 1
        assert result.day == 15
        assert result.hour == 10
        assert result.minute == 30

    def test_parse_chinese_format(self):
        """Test Chinese date format."""
        result = parse_date('2024年01月15日')
        assert result.year == 2024
        assert result.month == 1
        assert result.day == 15

    def test_parse_slash_format(self):
        """Test slash separated format."""
        result = parse_date('2024/01/15')
        assert result.year == 2024
        assert result.month == 1
        assert result.day == 15

    def test_parse_timestamp(self):
        """Test timestamp parsing."""
        ts = 1704067200
        result = parse_date(ts)
        assert result is not None

    def test_parse_timestamp_milliseconds(self):
        """Test millisecond timestamp."""
        ts = 1704067200000
        result = parse_date(ts)
        assert result is not None

    def test_parse_today_keyword(self):
        """Test 'today' keyword."""
        result = parse_date('today')
        now = datetime.now()
        assert result.year == now.year
        assert result.month == now.month
        assert result.day == now.day
        assert result.hour == 0
        assert result.minute == 0

    def test_parse_yesterday_keyword(self):
        """Test 'yesterday' keyword."""
        result = parse_date('yesterday')
        yesterday = datetime.now() - timedelta(days=1)
        assert result.year == yesterday.year
        assert result.month == yesterday.month
        assert result.day == yesterday.day
        assert result.hour == 0

    def test_parse_tomorrow_keyword(self):
        """Test 'tomorrow' keyword."""
        result = parse_date('tomorrow')
        tomorrow = datetime.now() + timedelta(days=1)
        assert result.year == tomorrow.year
        assert result.month == tomorrow.month
        assert result.day == tomorrow.day
        assert result.hour == 0

    def test_parse_none_with_default(self):
        """Test None input with default."""
        default = datetime(2024, 1, 1)
        result = parse_date(None, default=default)
        assert result == default

    def test_parse_invalid_returns_default(self):
        """Test invalid date string returns default."""
        result = parse_date('invalid-date')
        assert result is None

    def test_parse_empty_string(self):
        """Test empty string."""
        result = parse_date('')
        assert result is None


class TestParseDateRange:
    """Test parse_date_range function."""

    def test_parse_with_both_dates(self):
        """Test with start and end dates."""
        start, end = parse_date_range('2024-01-01', '2024-01-31')
        assert start.year == 2024
        assert start.month == 1
        assert start.day == 1
        assert end.month == 1
        assert end.day == 31

    def test_parse_with_only_end_date(self):
        """Test with only end date."""
        start, end = parse_date_range(end_date_str='2024-01-31')
        assert end.year == 2024
        assert end.month == 1
        assert end.day == 31
        assert start is not None

    def test_parse_default_today(self):
        """Test default today behavior."""
        start, end = parse_date_range()
        assert end.year == datetime.now().year


class TestFormatDate:
    """Test format_date function."""

    def test_format_default(self):
        """Test default format."""
        dt = datetime(2024, 1, 15)
        result = format_date(dt)
        assert result == '2024-01-15'

    def test_format_chinese(self):
        """Test Chinese format."""
        dt = datetime(2024, 1, 15)
        result = format_date(dt, '%Y年%m月%d日')
        assert result == '2024年01月15日'

    def test_format_none(self):
        """Test None input."""
        result = format_date(None)
        assert result is None

    def test_format_string_input(self):
        """Test string input is parsed first."""
        result = format_date('2024-01-15')
        assert result == '2024-01-15'


class TestGetDateRangeByPeriod:
    """Test get_date_range_by_period function."""

    def test_period_day(self):
        """Test day period."""
        start, end = get_date_range_by_period('day')
        now = datetime.now()
        assert start.hour == 0
        assert start.minute == 0
        assert end <= now

    def test_period_week(self):
        """Test week period."""
        start, end = get_date_range_by_period('week')
        now = datetime.now()
        assert start.weekday() == 0  # Monday
        assert end <= now

    def test_period_month(self):
        """Test month period."""
        start, end = get_date_range_by_period('month')
        now = datetime.now()
        assert start.day == 1
        assert start.month == now.month
        assert end <= now

    def test_period_year(self):
        """Test year period."""
        start, end = get_date_range_by_period('year')
        now = datetime.now()
        assert start.month == 1
        assert start.day == 1
        assert start.year == now.year

    def test_period_last_day(self):
        """Test last_day period."""
        start, end = get_date_range_by_period('last_day')
        assert end.hour == 23
        assert end.minute == 59

    def test_period_last_week(self):
        """Test last_week period."""
        start, end = get_date_range_by_period('last_week')
        assert start.weekday() == 0  # Monday
        assert end.weekday() == 6    # Sunday

    def test_period_last_month(self):
        """Test last_month period."""
        start, end = get_date_range_by_period('last_month')
        assert start.day == 1

    def test_period_unknown(self):
        """Test unknown period defaults to 30 days."""
        start, end = get_date_range_by_period('unknown')
        now = datetime.now()
        assert (now - start).days == 30


class TestIsValidDate:
    """Test is_valid_date function."""

    def test_valid_date(self):
        """Test valid date string."""
        assert is_valid_date('2024-01-15') is True

    def test_invalid_date(self):
        """Test invalid date string."""
        assert is_valid_date('not-a-date') is False


class TestGetMonthRange:
    """Test get_month_range function."""

    def test_january(self):
        """Test January range."""
        start, end = get_month_range(2024, 1)
        assert start.month == 1
        assert start.day == 1
        assert end.month == 1
        assert end.day == 31

    def test_february_leap_year(self):
        """Test February in leap year."""
        start, end = get_month_range(2024, 2)
        assert end.day == 29

    def test_december(self):
        """Test December (year boundary)."""
        start, end = get_month_range(2024, 12)
        assert start.month == 12
        assert start.day == 1
        assert end.month == 12
        assert end.day == 31


class TestGetWeekRange:
    """Test get_week_range function."""

    def test_week_1(self):
        """Test first week of year."""
        start, end = get_week_range(2024, 1)
        assert start.weekday() == 0  # Monday
        assert end.weekday() == 6    # Sunday


class TestParseQuarter:
    """Test parse_quarter function."""

    def test_parse_full_quarter_string(self):
        """Test 2024Q1 format."""
        year, quarter = parse_quarter('2024Q1')
        assert year == 2024
        assert quarter == 1

    def test_parse_quarter_with_hyphen(self):
        """Test 2024-Q1 format."""
        year, quarter = parse_quarter('2024-Q2')
        assert year == 2024
        assert quarter == 2

    def test_parse_quarter_current_year(self):
        """Test Q3 format (uses current year)."""
        year, quarter = parse_quarter('Q3')
        now = datetime.now()
        assert year == now.year
        assert quarter == 3


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
