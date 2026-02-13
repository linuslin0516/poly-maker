"""配置加载模块"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any
from dotenv import load_dotenv


def load_config() -> Dict[str, Any]:
    """加载配置文件和环境变量"""

    # 加载.env文件
    load_dotenv()

    # 加载YAML配置
    config_path = Path(__file__).parent.parent / "config.yaml"
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    # 添加环境变量
    config['env'] = {
        'private_key': os.getenv('PRIVATE_KEY'),
        'polygon_rpc': os.getenv('POLYGON_RPC_URL', 'https://polygon-rpc.com'),
        'clob_api_url': os.getenv('CLOB_API_URL', 'https://clob.polymarket.com'),
        'ws_url': os.getenv('WS_URL', 'wss://ws-subscriptions-clob.polymarket.com/ws/market'),
        'gamma_api_url': os.getenv('GAMMA_API_URL', 'https://gamma-api.polymarket.com'),
        'log_level': os.getenv('LOG_LEVEL', 'INFO'),
    }

    # 验证必需配置
    if not config['env']['private_key']:
        raise ValueError("PRIVATE_KEY未设置，请在.env文件中配置")

    return config


def get_spread_offset(config: Dict[str, Any]) -> float:
    """获取点差偏移"""
    return config['strategy']['spread_offset']


def get_order_size(config: Dict[str, Any]) -> float:
    """获取订单规模（USDC）"""
    return config['strategy']['order_size_usd']
