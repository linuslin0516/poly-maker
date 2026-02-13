#!/usr/bin/env python3
"""
Polymarket流动性奖励自动化做市商
目标：通过挂单赚取每日USDC奖励，避免订单成交
"""

import asyncio
import logging
import signal
import sys
from pathlib import Path

from src.config import load_config
from src.market_maker import PolymarketMaker
from src.logger import setup_logger


class GracefulExit(Exception):
    """优雅退出异常"""
    pass


def signal_handler(signum, frame):
    """处理退出信号"""
    raise GracefulExit()


async def main():
    """主函数"""
    # 设置日志
    logger = setup_logger()
    logger.info("=" * 60)
    logger.info("Polymarket流动性奖励做市商启动中...")
    logger.info("=" * 60)

    # 加载配置
    try:
        config = load_config()
        logger.info("配置加载成功")
    except Exception as e:
        logger.error(f"配置加载失败: {e}")
        return 1

    # 初始化做市商
    try:
        maker = PolymarketMaker(config)
        await maker.initialize()
        logger.info("做市商初始化成功")
    except Exception as e:
        logger.error(f"做市商初始化失败: {e}")
        return 1

    # 注册退出信号处理
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # 启动做市商
    try:
        logger.info("开始做市...")
        logger.info(f"目标市场数: {config['strategy']['target_markets']}")
        logger.info(f"点差偏移: {config['strategy']['spread_offset']*100:.1f}%")
        logger.info(f"订单规模: ${config['strategy']['order_size_usd']} USDC")
        logger.info("-" * 60)

        await maker.run()

    except GracefulExit:
        logger.info("\n收到退出信号，正在优雅关闭...")
        await maker.shutdown()
        logger.info("做市商已安全关闭")
        return 0

    except Exception as e:
        logger.error(f"运行时错误: {e}", exc_info=True)
        await maker.shutdown()
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
