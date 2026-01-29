import json
import os
from typing import Dict, List, Any, Optional

class ConfigManager:
    """配置管理器，处理配置的增删改查"""
    
    def __init__(self):
        self.config_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "qi_api_gas")
        self.config_file = os.path.join(self.config_dir, "qi_api.json")
        self._ensure_config_dir()
        self._load_config()
    
    def _ensure_config_dir(self):
        """确保配置目录存在"""
        os.makedirs(self.config_dir, exist_ok=True)
    
    def _load_config(self):
        """加载配置"""
        if os.path.exists(self.config_file):
            with open(self.config_file, "r", encoding="utf-8") as f:
                self.config = json.load(f)
        else:
            self.config = {
                "apis": {},
                "triggers": []
            }
            self._save_config()
    
    def _save_config(self):
        """保存配置"""
        with open(self.config_file, "w", encoding="utf-8") as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
    
    # API 配置管理
    def add_api(self, name: str, api_config: Dict[str, Any]):
        """添加 API 配置"""
        self.config["apis"][name] = api_config
        self._save_config()
    
    def edit_api(self, name: str, key: str, value: Any):
        """编辑 API 配置"""
        if name in self.config["apis"]:
            self.config["apis"][name][key] = value
            self._save_config()
            return True
        return False
    
    def delete_api(self, name: str):
        """删除 API 配置"""
        if name in self.config["apis"]:
            del self.config["apis"][name]
            self._save_config()
            return True
        return False
    
    def get_api(self, name: str) -> Optional[Dict[str, Any]]:
        """获取 API 配置"""
        return self.config["apis"].get(name)
    
    def list_apis(self) -> Dict[str, Any]:
        """获取所有 API 配置"""
        return self.config["apis"]
    
    # 触发配置管理
    def add_trigger(self, trigger_config: Dict[str, Any]):
        """添加触发配置"""
        self.config["triggers"].append(trigger_config)
        self._save_config()
        return len(self.config["triggers"]) - 1  # 返回索引
    
    def delete_trigger(self, index: int) -> bool:
        """删除触发配置"""
        if 0 <= index < len(self.config["triggers"]):
            del self.config["triggers"][index]
            self._save_config()
            return True
        return False
    
    def list_triggers(self) -> List[Dict[str, Any]]:
        """获取所有触发配置"""
        return self.config["triggers"]
    
    def get_trigger(self, index: int) -> Optional[Dict[str, Any]]:
        """获取触发配置"""
        if 0 <= index < len(self.config["triggers"]):
            return self.config["triggers"][index]
        return None

# 全局配置管理器实例
config_manager = ConfigManager()
