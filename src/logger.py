"""
Logging configuration for the accident detection system.
"""

import logging
import logging.handlers
import yaml
from pathlib import Path
from datetime import datetime

class AccidentLogger:
    """Centralized logging configuration."""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._initialized = True
        self.logger = self._setup_logger()
    
    @staticmethod
    def _setup_logger():
        """Setup logger with file and console handlers."""
        
        # Load config
        config_path = Path(__file__).parent.parent / "config" / "config.yaml"
        try:
            with open(config_path) as f:
                config = yaml.safe_load(f)
        except:
            config = {}
        
        log_config = config.get("logging", {})
        log_level = log_config.get("level", "INFO")
        log_file = log_config.get("log_file", "./output/accident_detection.log")
        max_log_size = log_config.get("max_log_size", 10485760)
        backup_count = log_config.get("backup_count", 5)
        
        # Create logger
        logger = logging.getLogger("AccidentDetection")
        logger.setLevel(getattr(logging, log_level))
        
        # Create log directory
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        # File handler with rotation
        fh = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=max_log_size,
            backupCount=backup_count
        )
        fh.setLevel(getattr(logging, log_level))
        
        # Console handler
        ch = logging.StreamHandler()
        ch.setLevel(getattr(logging, log_level))
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        fh.setFormatter(formatter)
        ch.setFormatter(formatter)
        
        logger.addHandler(fh)
        logger.addHandler(ch)
        
        return logger
    
    def get_logger(self):
        """Get the configured logger."""
        return self.logger


# Global logger instance
def get_logger():
    """Get the global logger instance."""
    return AccidentLogger().get_logger()
