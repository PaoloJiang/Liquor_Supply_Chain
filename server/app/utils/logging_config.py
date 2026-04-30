"""
日志配置工具
提供标准化的日志配置和管理功能
"""
import logging
import sys
import json
from datetime import datetime
from logging.handlers import RotatingFileHandler, TimedRotatingFileHandler
from pathlib import Path
import os


class JSONFormatter(logging.Formatter):
    """JSON 格式日志格式化器"""

    def __init__(self, include_extra: bool = True):
        super().__init__()
        self.include_extra = include_extra

    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno
        }

        # 添加请求上下文
        if hasattr(record, 'request_id'):
            log_data['request_id'] = record.request_id

        if hasattr(record, 'user_id'):
            log_data['user_id'] = record.user_id

        if hasattr(record, 'ip'):
            log_data['ip'] = record.ip

        if hasattr(record, 'endpoint'):
            log_data['endpoint'] = record.endpoint

        # 添加请求路径和方法
        if hasattr(record, 'path'):
            log_data['path'] = record.path

        if hasattr(record, 'method'):
            log_data['method'] = record.method

        # 添加额外字段
        if self.include_extra and record.args:
            try:
                log_data['extra'] = record.args
            except:
                pass

        # 添加异常信息
        if record.exc_info:
            log_data['exception'] = self.formatException(record.exc_info)

        return json.dumps(log_data, ensure_ascii=False)


class ColoredFormatter(logging.Formatter):
    """彩色日志格式化器（控制台输出）"""

    COLORS = {
        'DEBUG': '\033[36m',     # 青色
        'INFO': '\033[32m',      # 绿色
        'WARNING': '\033[33m',   # 黄色
        'ERROR': '\033[31m',     # 红色
        'CRITICAL': '\033[35m', # 紫色
        'RESET': '\033[0m'
    }

    def format(self, record: logging.LogRecord) -> str:
        color = self.COLORS.get(record.levelname, self.COLORS['RESET'])
        reset = self.COLORS['RESET']

        record.levelname = f"{color}{record.levelname}{reset}"
        record.msg = f"{color}{record.msg}{reset}"

        return super().format(record)


class RequestContextFilter(logging.Filter):
    """请求上下文过滤器"""

    def __init__(self):
        super().__init__()
        self.request_id = None
        self.user_id = None
        self.ip = None
        self.endpoint = None
        self.path = None
        self.method = None

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = getattr(self, 'request_id', None)
        record.user_id = getattr(self, 'user_id', None)
        record.ip = getattr(self, 'ip', None)
        record.endpoint = getattr(self, 'endpoint', None)
        record.path = getattr(self, 'path', None)
        record.method = getattr(self, 'method', None)
        return True


def setup_logging(log_dir: str = 'logs', log_level: str = 'INFO',
                 enable_file: bool = True, enable_console: bool = True,
                 enable_json: bool = True, max_bytes: int = 10*1024*1024,
                 backup_count: int = 5):
    """
    设置日志配置

    Args:
        log_dir: 日志目录
        log_level: 日志级别
        enable_file: 是否启用文件日志
        enable_console: 是否启用控制台日志
        enable_json: 是否使用 JSON 格式
        max_bytes: 单个日志文件最大大小
        backup_count: 保留的备份文件数量
    """
    # 创建日志目录
    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)

    # 获取根日志记录器
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, log_level.upper()))

    # 清除现有处理器
    logger.handlers.clear()

    # 创建上下文过滤器
    context_filter = RequestContextFilter()

    # 控制台处理器
    if enable_console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.DEBUG)

        if enable_json:
            console_formatter = JSONFormatter()
        else:
            console_formatter = ColoredFormatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )

        console_handler.setFormatter(console_formatter)
        console_handler.addFilter(context_filter)
        logger.addHandler(console_handler)

    # 文件处理器（JSON格式）
    if enable_file:
        file_handler = RotatingFileHandler(
            log_path / 'app.log',
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(JSONFormatter())
        file_handler.addFilter(context_filter)
        logger.addHandler(file_handler)

        # 错误日志单独记录
        error_handler = RotatingFileHandler(
            log_path / 'error.log',
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding='utf-8'
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(JSONFormatter())
        error_handler.addFilter(context_filter)
        logger.addHandler(error_handler)

    return logger


class RequestLogger:
    """请求日志记录器"""

    def __init__(self, app=None):
        self.app = app
        self.logger = logging.getLogger('request')

    def init_app(self, app):
        """初始化应用"""
        self.app = app

        @app.before_request
        def before_request():
            from flask import request, g

            # 记录请求开始时间
            g.request_start_time = datetime.utcnow()

            # 记录请求信息
            self.logger.info(
                f"请求开始",
                extra={
                    'path': request.path,
                    'method': request.method,
                    'ip': request.remote_addr
                }
            )

        @app.after_request
        def after_request(response):
            from flask import request, g

            # 计算请求耗时
            if hasattr(g, 'request_start_time'):
                duration = (datetime.utcnow() - g.request_start_time).total_seconds()

                # 记录请求结束
                self.logger.info(
                    f"请求完成",
                    extra={
                        'path': request.path,
                        'method': request.method,
                        'status': response.status_code,
                        'duration': duration
                    }
                )

            return response

        @app.teardown_request
        def teardown_request(exception):
            if exception:
                self.logger.error(
                    f"请求异常",
                    extra={
                        'exception': str(exception)
                    }
                )

    def log_request(self, message: str, **kwargs):
        """记录请求日志"""
        self.logger.info(message, extra=kwargs)

    def log_error(self, message: str, **kwargs):
        """记录错误日志"""
        self.logger.error(message, extra=kwargs)

    def log_warning(self, message: str, **kwargs):
        """记录警告日志"""
        self.logger.warning(message, extra=kwargs)


# 创建全局请求日志记录器
request_logger = RequestLogger()
