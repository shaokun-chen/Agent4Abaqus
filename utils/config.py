"""配置管理模块"""

import json
from pathlib import Path
from typing import Dict, Any


class Config:
    """配置管理类"""

    _instance = None
    _config = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Config, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        if self._config is None:
            self.load_config()

    def load_config(self, config_path: str = None):
        """
        加载配置文件

        Args:
            config_path: 配置文件路径，默认为项目根目录下的config.json
        """
        if config_path is None:
            project_root = Path(__file__).parent.parent
            config_path = project_root / "config.json"

        with open(config_path, 'r', encoding='utf-8') as f:
            self._config = json.load(f)

    def get(self, key: str, default=None) -> Any:
        """
        获取配置值

        Args:
            key: 配置键，支持点号分隔的嵌套键，如 'abaqus.command'
            default: 默认值

        Returns:
            配置值
        """
        keys = key.split('.')
        value = self._config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def get_abaqus_command(self) -> str:
        """获取ABAQUS命令"""
        return self.get('abaqus.command', r"D:\Software\ABAQUS2020\Commands\abq2020.bat")

    def get_abaqus_version(self) -> str:
        """获取ABAQUS版本"""
        return self.get('abaqus.version', '2020')

    def get_working_dir(self) -> str:
        """获取工作目录"""
        return self.get('abaqus.working_dir', 'workspace')

    def get_api_key(self) -> str:
        """获取API密钥"""
        return self.get('llm.api_key', 'sk-41af1a219cfa471986a1373b6977ef55')

    def get_base_url(self) -> str:
        """获取API基础URL"""
        return self.get('llm.base_url', 'https://api.deepseek.com')

    def get_model(self) -> str:
        """获取模型名称"""
        return self.get('llm.model', 'deepseek-chat')

    def get_temperature(self) -> float:
        """获取温度参数"""
        return self.get('llm.temperature', 0.7)

    def get_max_tokens(self) -> int:
        """获取最大token数"""
        return self.get('llm.max_tokens', 4000)

    def get_planner_system_prompt(self) -> str:
        """获取planner系统prompt"""
        return self.get('prompts.planner_system', '你是一个ABAQUS有限元分析专家。')

    def get_code_generator_system_prompt(self) -> str:
        """获取code generator系统prompt"""
        return self.get('prompts.code_generator_system', '你是一个ABAQUS Python脚本专家。')

    def get_code_requirements_prompt(self) -> str:
        """获取代码要求prompt"""
        return self.get('prompts.code_requirements', '生成完整的ABAQUS Python脚本。')

    def get_script_config(self) -> Dict[str, Any]:
        """获取脚本配置"""
        return {
            "mode": self.get('script.mode', 'stages'),
            "stages": self.get('script.stages', ['part', 'property', 'assembly', 'step', 'interaction', 'load', 'mesh', 'optimization', 'job']),
            "max_retries": self.get('script.max_retries', 3)
        }

    def get_max_retries(self) -> int:
        """获取最大重试次数"""
        return self.get('script.max_retries', 3)

    def is_stages_mode(self) -> bool:
        """是否使用分阶段脚本模式"""
        return self.get('script.mode', 'stages') == 'stages'

    def get_deep_think_config(self) -> Dict[str, Any]:
        """获取深度思考配置"""
        return {
            "enabled": self.get('llm.deep_think.enabled', False),
            "budget_tokens": self.get('llm.deep_think.budget_tokens', 10000)
        }

    def get_extra_body(self) -> Dict[str, Any]:
        """根据 base_url 返回对应的 extra_body 参数
        
        不同平台的深度思考参数：
        - DeepSeek: reasoning_effort: "high"
        - 阿里云 DashScope (Qwen): enable_thinking: true, thinking_budget
        - 豆包 (ByteDance): thinking_budget
        - GLM (智谱): thinking_budget
        - OpenAI (o1/o3): reasoning_effort
        - Gemini 2.0 Flash Thinking: thinkingBudget
        - 其他平台: 空字典
        """
        deep_think = self.get_deep_think_config()
        if not deep_think["enabled"]:
            return {}
        
        base_url = self.get_base_url().lower()
        budget = deep_think["budget_tokens"]
        
        if "deepseek.com" in base_url:
            return {"reasoning_effort": "high"}
        
        elif "dashscope.aliyuncs.com" in base_url:
            return {
                "enable_thinking": True,
                "thinking_budget": budget
            }
        
        elif "ark.cn-beijing.volces.com" in base_url:
            return {"thinking": {"type": "enabled", "budget_tokens": budget}}
        
        elif "open.bigmodel.cn" in base_url:
            return {"thinking": {"type": "enabled", "budget_tokens": budget}}
        
        elif "api.minimax.chat" in base_url:
            return {"thinking_budget": budget}
        
        elif "openai.com" in base_url:
            return {"reasoning_effort": "high"}
        
        elif "generativelanguage.googleapis.com" in base_url:
            return {"thinkingConfig": {"thinkingBudget": budget}}
        
        else:
            return {}


# 全局配置实例
config = Config()
