"""
统一日志配置模块 - 整合所有日志功能
包含：多层级日志管理器
"""

import logging
import os
import sys
from datetime import datetime
from pathlib import Path
import multiprocessing as mp


# ==================== 工具函数 ====================

class SafeFileHandler(logging.FileHandler):
    """文件日志写入失败时避免由 logging 输出内部堆栈。"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._write_failure_reported = False

    def handleError(self, record):
        exception_type, exception, _ = sys.exc_info()
        if isinstance(exception, OSError) and exception.errno == 28:
            if not self._write_failure_reported:
                self._write_failure_reported = True
                print(
                    "日志写入失败：磁盘空间不足。请清理磁盘或日志目录后重试。",
                    file=sys.stderr,
                )
            return
        super().handleError(record)

def _get_process_id() -> str:
    """获取当前进程ID"""
    return str(os.getpid())


def _get_process_name() -> str:
    """获取当前进程名称"""
    current_process = mp.current_process()
    return f"{current_process.name}(PID:{os.getpid()})"


def _ensure_dir_exists(dir_path: str):
    """
    确保目录存在，如果不存在则创建
    
    Args:
        dir_path: 目录路径
    """
    if not os.path.exists(dir_path):
        Path(dir_path).mkdir(parents=True, exist_ok=True)


# Note: reverted safe_str removal — original logger behavior restored.
# If needed, the safe_str helper was previously added; this revert uses str() directly.


# ==================== MultiLevelLogger 主类 ====================

class MultiLevelLogger:
    """
    多层级日志管理器（进程安全）
    通过进程ID确保多进程环境下的日志安全
    """
    
    def __init__(self, log_base_dir: str = 'logs', script_name: str = 'default',
                 detail_script_name: str = None):
        """
        初始化日志管理器
        
        Args:
            log_base_dir: 日志根目录，默认 'logs'
            script_name: 主日志和错误日志的脚本名称，用于区分不同程序的日志
            detail_script_name: 明细日志的脚本名称；未提供时使用 script_name
        """
        self.log_base_dir = log_base_dir
        self.script_name = script_name
        self.detail_script_name = detail_script_name or script_name
        self.process_id = _get_process_id()
        self.process_name = _get_process_name()
        
        # 创建基础日志目录
        self.main_log_dir = os.path.join(log_base_dir, 'main', self.script_name)
        self.detail_log_dir = os.path.join(log_base_dir, 'detail', self.detail_script_name)
        self.error_log_dir = os.path.join(log_base_dir, 'error', self.script_name)
        
        _ensure_dir_exists(self.main_log_dir)
        _ensure_dir_exists(self.detail_log_dir)
        _ensure_dir_exists(self.error_log_dir)
        
        # 日志器缓存
        self.loggers = {}
        
    
    def _get_main_formatter(self):
        """获取主日志格式器"""
        return logging.Formatter(
            '%(asctime)s - %(levelname)s - [%(name)s] - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
    
    def _get_error_formatter(self):
        """获取错误日志格式器"""
        return logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
    
    def _get_detail_formatter(self):
        """获取详细日志格式器"""
        return logging.Formatter(
            '%(asctime)s - %(levelname)s - [%(processName)s] - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
    
    def get_main_logger(self, filename: str):
        """
        获取主日志器
        
        Args:
            filename: 文件名（不含.log扩展名），如 'main'
        
        Returns:
            logging.Logger: 主日志器实例
        """
        logger_name = f'main_{filename}'
        
        if logger_name not in self.loggers:
            logger = logging.getLogger(logger_name)
            logger.setLevel(logging.INFO)
            logger.propagate = False
            
            if logger.handlers:
                logger.handlers.clear()
            
            # 主日志文件，使用覆盖写模式 'w'
            log_file = os.path.join(self.main_log_dir, f'{filename}.log')
            file_handler = SafeFileHandler(log_file, encoding='utf-8', mode='a')
            file_handler.setLevel(logging.INFO)
            file_handler.setFormatter(self._get_main_formatter())
            logger.addHandler(file_handler)
            
            # 控制台处理器（仅主进程）
            if self.process_id == str(os.getpid()) and mp.current_process().name == 'MainProcess':
                console_handler = logging.StreamHandler()
                console_handler.setLevel(logging.INFO)
                console_formatter = logging.Formatter(
                    '%(asctime)s - %(levelname)s - %(message)s',
                    datefmt='%Y-%m-%d %H:%M:%S'
                )
                console_handler.setFormatter(console_formatter)
                logger.addHandler(console_handler)
            
            self.loggers[logger_name] = logger
        
        return self.loggers[logger_name]
    
    def get_error_logger(self, filename: str):
        """
        获取错误日志器
        
        Args:
            filename: 文件名（不含.log扩展名），如 'error'
        
        Returns:
            logging.Logger: 错误日志器实例
        """
        logger_name = f'error_{filename}'
        
        if logger_name not in self.loggers:
            logger = logging.getLogger(logger_name)
            logger.setLevel(logging.ERROR)
            logger.propagate = False
            
            if logger.handlers:
                logger.handlers.clear()
            
            # 错误日志文件，使用覆盖写模式 'w'
            log_file = os.path.join(self.error_log_dir, f'{filename}.log')
            from logging.handlers import RotatingFileHandler
            file_handler = RotatingFileHandler(
                log_file,
                maxBytes=10*1024*1024,  # 10MB
                backupCount=5,
                encoding='utf-8'
            )
            file_handler.setLevel(logging.ERROR)
            file_handler.setFormatter(self._get_error_formatter())
            logger.addHandler(file_handler)
            
            self.loggers[logger_name] = logger
        
        return self.loggers[logger_name]
    
    def get_detail_logger(self, filename: str):
        """
        获取详细日志器（每个文件独立，进程安全）
        
        Args:
            filename: 文件名（不含.log扩展名），如 'ZPODETAIL'
        
        Returns:
            logging.Logger: 详细日志器实例
        """
        logger_name = f'detail_{filename}_{self.process_id}'
        
        if logger_name not in self.loggers:
            logger = logging.getLogger(logger_name)
            logger.setLevel(logging.INFO)
            logger.propagate = False
            
            if logger.handlers:
                logger.handlers.clear()
            
            # 详细日志文件，使用覆盖写模式 'w'
            log_file = os.path.join(self.detail_log_dir, f'{filename}.log')
            file_handler = SafeFileHandler(log_file, encoding='utf-8', mode='w')
            file_handler.setLevel(logging.INFO)
            file_handler.setFormatter(self._get_detail_formatter())
            logger.addHandler(file_handler)
            
            self.loggers[logger_name] = logger
        
        return self.loggers[logger_name]
    
    def log_main(self, level: str, message: str, filename: str):
        """
        记录主日志（不带堆栈）
        
        Args:
            level: 日志级别 ('info', 'warning', 'error', 'debug')
            message: 日志内容
            filename: 文件名（不含.log扩展名），如 'main'
        """
        logger = self.get_main_logger(filename)
        safe_message = str(message)
        getattr(logger, level)(safe_message)
    
    def log_error(self, message: str, filename: str, exc_info: bool = False):
        """
        记录错误日志（汇总，不包含堆栈）
        
        Args:
            message: 错误信息
            filename: 文件名（不含.log扩展名），如 'error'
            exc_info: 保留以兼容现有调用，错误日志不包含异常堆栈
        """
        logger = self.get_error_logger(filename)
        safe_message = str(message)
        logger.error(f"{safe_message}\n\n")
    
    def log_detail(self, filename: str, level: str, message: str):
        """
        记录详细日志（某个任务/表，不带堆栈）
        
        Args:
            filename: 文件名（不含.log扩展名），如 'ZPODETAIL'
            level: 日志级别
            message: 日志内容
        """
        logger = self.get_detail_logger(filename)
        safe_message = str(message)
        getattr(logger, level)(safe_message)
    
    def log_detail_error(self, filename: str, message: str, exc_info: bool = False,
                        error_filename: str = None):
        """
        记录详细日志的错误（同时记录到错误汇总）
        
        - 详细日志：记录错误消息（不带堆栈）
        - 错误汇总：记录错误消息（不包含堆栈）
        
        Args:
            filename: 详细日志文件名（不含.log扩展名），如 'ZPODETAIL'
            message: 错误信息
            exc_info: 保留以兼容现有调用，错误日志不包含异常堆栈
            error_filename: 错误日志文件名（不含.log扩展名），如不传则使用 filename
        """
        # 详细日志：只记录错误消息（不带堆栈）
        logger = self.get_detail_logger(filename)
        safe_message = str(message)
        logger.error(safe_message)
        
        # 错误汇总：只记录错误消息
        if error_filename is None:
            error_filename = filename
        
        error_logger = self.get_error_logger(error_filename)
        error_logger.error(f"[{filename}] {safe_message}\n\n")


    def log_main_detail(self, level: str, message: str, main_filename: str, detail_filename: str):
        """
        同时记录主日志和详细日志（不带堆栈）
        
        适用于需要同时记录到主日志汇总和详细任务日志的场景
        
        Args:
            level: 日志级别 ('info', 'warning', 'error', 'debug')
            message: 日志内容
            main_filename: 主日志文件名（不含.log扩展名），如 'main'
            detail_filename: 详细日志文件名（不含.log扩展名），如 'ZPODETAIL'
        """
        # 记录主日志
        safe_message = str(message)
        main_logger = self.get_main_logger(main_filename)
        getattr(main_logger, level)(safe_message)
        
        # 记录详细日志
        detail_logger = self.get_detail_logger(detail_filename)
        getattr(detail_logger, level)(safe_message)


    def log_main_detail_error(self, message: str, main_filename: str, detail_filename: str, 
                            exc_info: bool = False, error_filename: str = None):
        """
        同时记录错误到主日志、详细日志和错误汇总
        
        - 主日志：记录错误消息（不带堆栈）
        - 详细日志：记录错误消息（不带堆栈）
        - 错误汇总：记录错误消息（不包含堆栈）
        
        Args:
            message: 错误信息
            main_filename: 主日志文件名（不含.log扩展名），如 'main'
            detail_filename: 详细日志文件名（不含.log扩展名），如 'ZPODETAIL'
            exc_info: 保留以兼容现有调用，错误日志不包含异常堆栈
            error_filename: 错误日志文件名（不含.log扩展名），如不传则使用 detail_filename
        """
        safe_message = str(message)
        # 主日志：记录错误消息
        main_logger = self.get_main_logger(main_filename)
        main_logger.error(safe_message)
        
        # 详细日志：记录错误消息
        detail_logger = self.get_detail_logger(detail_filename)
        detail_logger.error(safe_message)
        
        # 错误汇总：只记录错误消息
        if error_filename is None:
            error_filename = detail_filename
        
        error_logger = self.get_error_logger(error_filename)
        error_logger.error(f"[{detail_filename}] {safe_message}\n\n")
            
    
    def close_logger(self, log_type: str, filename: str):
        """
        关闭指定的日志器
        
        Args:
            log_type: 日志类型 ('main', 'error', 'detail')
            filename: 文件名（不含.log扩展名）
        """
        if log_type == 'main':
            logger_name = f'main_{filename}'
        elif log_type == 'error':
            logger_name = f'error_{filename}'
        elif log_type == 'detail':
            logger_name = f'detail_{filename}_{self.process_id}'
        else:
            raise ValueError(f"不支持的日志类型: {log_type}")
        
        if logger_name in self.loggers:
            logger = self.loggers[logger_name]
            for handler in logger.handlers[:]:
                handler.close()
                logger.removeHandler(handler)
            del self.loggers[logger_name]
    
    def close_all(self):
        """关闭所有日志器，释放资源"""
        for logger in self.loggers.values():
            for handler in logger.handlers[:]:
                handler.close()
                logger.removeHandler(handler)
        self.loggers.clear()
        logging.shutdown()