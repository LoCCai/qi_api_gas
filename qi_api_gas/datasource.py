from typing import Dict, List, Any, Optional
import re
from src.utils.basic_fx import get_data_range

class DataSource:
    """数据源类，处理 API 调用和数据解析"""
    
    @staticmethod
    async def fetch_api_data(
        url: str,
        method: str = "GET",
        headers: Optional[Dict] = None,
        params: Optional[Dict] = None,
        data: Optional[Dict] = None
    ) -> Any:
        """获取 API 数据"""
        try:
            result = await get_data_range(
                url=url,
                method=method,
                headers=headers or {},
                params=params or {},
                data=data or {},
                parse_json=True
            )
            return result
        except Exception as e:
            print(f"API 请求失败: {e}")
            return None
    
    @staticmethod
    def parse_response(data: Dict[str, Any], parse_rule: str) -> Any:
        """解析响应数据"""
        if not parse_rule:
            return data
        
        try:
            # 处理数组索引
            parse_rule = re.sub(r"\\[(\\d+)\\]", r".\1", parse_rule)
            # 分割路径
            parts = parse_rule.split(".")
            result = data
            for part in parts:
                if part.isdigit():
                    result = result[int(part)]
                else:
                    result = result[part]
            return result
        except Exception as e:
            print(f"解析失败: {e}")
            return data
    
    @staticmethod
    def format_response(data: Any, response_format: str) -> str:
        """格式化响应数据"""
        if not response_format:
            return str(data)
        
        try:
            if isinstance(data, dict):
                for key, value in data.items():
                    response_format = response_format.replace(f"{{{key}}}", str(value))
            elif isinstance(data, list):
                # 处理列表
                for i, item in enumerate(data):
                    if isinstance(item, dict):
                        for key, value in item.items():
                            response_format = response_format.replace(f"{{{i}.{key}}}", str(value))
                    else:
                        response_format = response_format.replace(f"{{{i}}}", str(item))
            else:
                response_format = response_format.replace("{data}", str(data))
            return response_format
        except Exception as e:
            print(f"格式化失败: {e}")
            return str(data)
    
    @staticmethod
    def encapsulate_data(api_name: str, data: Any) -> Dict[str, Any]:
        """封装数据"""
        return {
            "api_name": api_name,
            "data": data,
            "timestamp": "{{timestamp}}"  # 占位符，实际使用时替换
        }
