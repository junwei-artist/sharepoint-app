"""
Configuration loader from YAML file
"""
import os
import yaml
from pathlib import Path
from typing import Any, Dict
from lib.resource_path import resource_path


class Config:
    """Configuration manager"""
    
    def __init__(self, config_path: str = None):
        """Load configuration from YAML file"""
        if config_path is None:
            # Default to config/settings.yaml relative to app directory
            # Use resource_path to handle both dev and bundled paths
            config_path = resource_path("config/settings.yaml")
        
        self.config_path = Path(config_path)
        self._config: Dict[str, Any] = {}
        self.load()
    
    def load(self) -> None:
        """Load configuration from YAML file"""
        if not self.config_path.exists():
            # Create default config if it doesn't exist
            self._create_default_config()
        
        with open(self.config_path, 'r') as f:
            self._config = yaml.safe_load(f) or {}
    
    def _create_default_config(self) -> None:
        """Create default configuration file"""
        default_config = {
            "server": {
                "host": "0.0.0.0",
                "port": 8000,
                "title": "SharePoint Local API",
                "version": "1.0.0",
                "read_only": False
            },
            "storage": {
                "root_folder": ""
            },
            "security": {
                "secret_key": "your-secret-key-change-in-production",
                "algorithm": "HS256",
                "access_token_expire_minutes": 30,
                "cors_origins": ["*"]
            },
            "thumbnails": {
                "size": 300,
                "cache_dir": ".thumbnails"
            },
            "database": {
                "sqlite_path": "sharepoint.db"
            },
            "logging": {
                "level": "INFO",
                "file": "logs/server.log",
                "max_bytes": 10485760,
                "backup_count": 5
            }
        }
        
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, 'w') as f:
            yaml.dump(default_config, f, default_flow_style=False)
        
        self._config = default_config
    
    def save(self) -> None:
        """Save configuration to YAML file"""
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, 'w') as f:
            yaml.dump(self._config, f, default_flow_style=False)
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value using dot notation (e.g., 'server.port')"""
        keys = key.split('.')
        value = self._config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value
    
    def set(self, key: str, value: Any) -> None:
        """Set configuration value using dot notation"""
        keys = key.split('.')
        config = self._config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
    
    @property
    def root_folder(self) -> str:
        """Get root folder path"""
        folder = self.get("storage.root_folder", "")
        if not folder:
            # Default to shared_files in project root
            app_dir = Path(__file__).parent.parent.parent
            folder = str(app_dir / "shared_files")
        return os.path.abspath(folder)
    
    @root_folder.setter
    def root_folder(self, value: str) -> None:
        """Set root folder path"""
        self.set("storage.root_folder", value)
    
    @property
    def server_host(self) -> str:
        """Get server host"""
        return self.get("server.host", "0.0.0.0")
    
    @property
    def server_port(self) -> int:
        """Get server port"""
        return self.get("server.port", 8000)


# Global config instance
_config_instance: Config = None


def get_config(config_path: str = None) -> Config:
    """Get global configuration instance"""
    global _config_instance
    if _config_instance is None:
        _config_instance = Config(config_path)
    return _config_instance


def reload_config(config_path: str = None) -> Config:
    """Reload configuration"""
    global _config_instance
    _config_instance = Config(config_path)
    return _config_instance

