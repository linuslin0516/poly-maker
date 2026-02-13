#!/usr/bin/env python3
"""检查流动性奖励收益"""

import sys
from pathlib import Path

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import datetime, timedelta
import asyncio
import logging
from src.config import load_config
from src.logger import setup_logger


async def check_rewards():
    """查询最近的奖励收益"""

    logger = setup_logger()
    config = load_config()

    logger.info("=" * 60)
    logger.info("查询Polymarket流动性奖励")
    logger.info("=" * 60)

    # TODO: 从链上查询USDC余额变化
    # 1. 获取当前USDC余额
    # 2. 查询历史转账记录（来自Polymarket的奖励地址）
    # 3. 计算累计收益

    logger.info("功能开发中，请在Polygon浏览器手动查询：")
    logger.info(f"https://polygonscan.com/address/你的钱包地址")
    logger.info("\n查找来自Polymarket奖励合约的USDC转账")

    # 模拟输出
    print("\n" + "=" * 60)
    print("最近7天奖励统计（示例）")
    print("=" * 60)

    for i in range(7, 0, -1):
        date = datetime.now() - timedelta(days=i)
        # 模拟数据
        reward = 0.0  # TODO: 从链上查询
        print(f"{date.strftime('%Y-%m-%d')} | ${reward:.2f} USDC")

    print("=" * 60)
    print(f"累计收益: $0.00 USDC")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(check_rewards())
