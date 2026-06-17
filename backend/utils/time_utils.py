from datetime import datetime, timedelta
from typing import Optional

class TimeUtils:
    """
    时间工具函数
    """
    
    @staticmethod
    def get_current_timestamp() -> str:
        """获取当前时间戳"""
        return datetime.now().isoformat()
    
    @staticmethod
    def get_today_start() -> datetime:
        """获取今天的开始时间"""
        now = datetime.now()
        return now.replace(hour=0, minute=0, second=0, microsecond=0)
    
    @staticmethod
    def get_today_end() -> datetime:
        """获取今天的结束时间"""
        now = datetime.now()
        return now.replace(hour=23, minute=59, second=59, microsecond=999999)
    
    @staticmethod
    def get_days_ago(days: int) -> datetime:
        """获取 N 天前的时间"""
        return datetime.now() - timedelta(days=days)
    
    @staticmethod
    def format_date(date_obj: datetime, format_str: str = "%Y-%m-%d") -> str:
        """格式化日期"""
        return date_obj.strftime(format_str)
    
    @staticmethod
    def is_same_day(date1: datetime, date2: datetime) -> bool:
        """判断两个日期是否是同一天"""
        return date1.date() == date2.date()
    
    @staticmethod
    def get_week_start() -> datetime:
        """获取本周的开始时间（周一）"""
        now = datetime.now()
        start_of_week = now - timedelta(days=now.weekday())
        return start_of_week.replace(hour=0, minute=0, second=0, microsecond=0)
    
    @staticmethod
    def get_month_start() -> datetime:
        """获取本月的开始时间"""
        now = datetime.now()
        return now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
