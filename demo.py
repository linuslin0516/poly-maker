#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Polymarket做市商演示模式
不需要私钥，使用模拟数据展示系统运行效果
"""

import asyncio
import logging
import sys
import io
from datetime import datetime
import random

# 修复Windows控制台编码
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)-8s | %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger("PolyMaker.Demo")


class DemoMarketMaker:
    """演示模式做市商"""

    def __init__(self):
        self.markets = self._generate_demo_markets()
        self.active_markets = []
        self.orders = {}
        self.inventory = {}
        self.total_score = 0

    def _generate_demo_markets(self):
        """生成演示市场数据"""
        market_names = [
            "特朗普赢得2024大选？",
            "比特币2026年1月突破10万美元？",
            "美联储2026年Q1降息？",
            "以太坊超过5000美元？",
            "特斯拉股价年底前突破300？"
        ]

        markets = []
        for i, name in enumerate(market_names):
            midpoint = 0.3 + random.random() * 0.4  # 0.3-0.7之间
            markets.append({
                'id': f'market_{i+1}',
                'name': name,
                'midpoint': midpoint,
                'volume_24h': random.randint(5000, 50000),
                'spread': 0.02 + random.random() * 0.03,  # 2-5%
                'liquidity': random.randint(10000, 100000)
            })
        return markets

    async def run_demo(self):
        """运行演示"""
        logger.info("=" * 70)
        logger.info("Polymarket流动性奖励做市商 - 演示模式")
        logger.info("=" * 70)
        logger.info("注意：这是演示模式，使用模拟数据，不会发送真实订单")
        logger.info("")

        # 第1阶段：市场选择
        await self._demo_market_selection()
        await asyncio.sleep(2)

        # 第2阶段：订单创建
        await self._demo_order_creation()
        await asyncio.sleep(2)

        # 第3阶段：运行监控（30秒）
        await self._demo_monitoring()

        # 总结
        await self._demo_summary()

    async def _demo_market_selection(self):
        """演示市场选择"""
        logger.info("📊 阶段1：市场选择和评分")
        logger.info("-" * 70)

        # 显示所有市场
        logger.info(f"发现 {len(self.markets)} 个活跃市场：")
        logger.info("")

        for i, market in enumerate(self.markets, 1):
            # 计算评分
            score = (
                market['volume_24h'] * 0.3 +
                market['liquidity'] * 0.4 +
                (1 / max(market['spread'], 0.01)) * 0.3 * 1000
            )
            market['score'] = score

            logger.info(f"{i}. {market['name']}")
            logger.info(f"   中点: {market['midpoint']:.3f} | "
                       f"24h交易量: ${market['volume_24h']:,} | "
                       f"点差: {market['spread']*100:.2f}% | "
                       f"评分: {score:.0f}")

        # 选择前5个
        sorted_markets = sorted(self.markets, key=lambda x: x['score'], reverse=True)
        self.active_markets = sorted_markets[:5]

        logger.info("")
        logger.info(f"✅ 已选择评分最高的 5 个市场进行做市")
        logger.info("")

    async def _demo_order_creation(self):
        """演示订单创建"""
        logger.info("📝 阶段2：创建挂单")
        logger.info("-" * 70)

        spread_offset = 0.03  # 3%点差偏移
        order_size_usd = 50   # 每单50 USDC

        total_orders = 0

        for market in self.active_markets:
            market_id = market['id']
            midpoint = market['midpoint']

            logger.info(f"\n市场: {market['name']}")
            logger.info(f"中点价格: ${midpoint:.4f}")

            # 创建买单（低于中点）
            buy_orders = []
            for i in range(2):
                offset = spread_offset * (1 + i * 0.5)
                price = max(0.01, midpoint - offset)
                size = order_size_usd / price
                buy_orders.append({
                    'side': 'BUY',
                    'price': price,
                    'size': size,
                    'value': order_size_usd
                })
                logger.info(f"  📈 买单 #{i+1}: {size:.0f}股 @ ${price:.4f} "
                           f"(距中点 {offset*100:.1f}%, 价值${order_size_usd})")
                total_orders += 1

            # 创建卖单（高于中点）
            sell_orders = []
            for i in range(2):
                offset = spread_offset * (1 + i * 0.5)
                price = min(0.99, midpoint + offset)
                size = order_size_usd / price
                sell_orders.append({
                    'side': 'SELL',
                    'price': price,
                    'size': size,
                    'value': order_size_usd
                })
                logger.info(f"  📉 卖单 #{i+1}: {size:.0f}股 @ ${price:.4f} "
                           f"(距中点 +{offset*100:.1f}%, 价值${order_size_usd})")
                total_orders += 1

            self.orders[market_id] = buy_orders + sell_orders

        logger.info("")
        logger.info(f"✅ 成功创建 {total_orders} 个订单（每市场4个订单）")
        logger.info("")

    async def _demo_monitoring(self):
        """演示运行监控"""
        logger.info("📡 阶段3：实时监控（演示30秒）")
        logger.info("-" * 70)
        logger.info("")

        for tick in range(6):  # 30秒，每5秒一次
            # 模拟市场变化
            for market in self.active_markets:
                # 价格随机波动±1%
                market['midpoint'] *= (1 + (random.random() - 0.5) * 0.02)
                market['midpoint'] = max(0.01, min(0.99, market['midpoint']))

            # 显示状态
            logger.info(f"⏰ [{tick*5}s] 系统状态:")

            # 订单状态
            total_orders = sum(len(orders) for orders in self.orders.values())
            buy_orders = sum(1 for orders in self.orders.values()
                           for o in orders if o['side'] == 'BUY')
            sell_orders = total_orders - buy_orders

            logger.info(f"  订单: {total_orders}个活跃 (买:{buy_orders} | 卖:{sell_orders})")

            # 库存状态（模拟）
            if random.random() < 0.2:  # 20%概率模拟成交
                random_market = random.choice(self.active_markets)
                if random_market['id'] not in self.inventory:
                    self.inventory[random_market['id']] = {
                        'yes_tokens': 0,
                        'no_tokens': 0
                    }

                if random.random() < 0.5:
                    self.inventory[random_market['id']]['yes_tokens'] += 50
                    logger.info(f"  ⚠️  买单被成交：获得50 YES代币 ({random_market['name']})")
                else:
                    self.inventory[random_market['id']]['no_tokens'] += 50
                    logger.info(f"  ⚠️  卖单被成交：获得50 NO代币 ({random_market['name']})")

            # 显示库存
            if self.inventory:
                total_tokens = sum(
                    inv['yes_tokens'] + inv['no_tokens']
                    for inv in self.inventory.values()
                )
                logger.info(f"  库存: 持有 {total_tokens} 个代币（将自动再平衡）")
            else:
                logger.info(f"  库存: 无持仓（理想状态）")

            # 累积评分（模拟）
            self.total_score += random.randint(50, 150)
            logger.info(f"  累积评分: {self.total_score} 分")

            # 市场价格变化
            sample_market = random.choice(self.active_markets)
            logger.info(f"  价格示例: {sample_market['name'][:20]}... "
                       f"中点=${sample_market['midpoint']:.4f}")

            logger.info("")

            if tick < 5:
                await asyncio.sleep(5)

        logger.info("✅ 监控演示完成")
        logger.info("")

    async def _demo_summary(self):
        """演示总结"""
        logger.info("=" * 70)
        logger.info("📊 运行总结（30秒演示期间）")
        logger.info("=" * 70)

        # 订单统计
        total_orders = sum(len(orders) for orders in self.orders.values())
        total_value = sum(
            sum(o['value'] for o in orders)
            for orders in self.orders.values()
        )

        logger.info(f"活跃市场: {len(self.active_markets)} 个")
        logger.info(f"挂单数量: {total_orders} 个")
        logger.info(f"挂单总价值: ${total_value:.2f} USDC")
        logger.info("")

        # 成交统计
        if self.inventory:
            fills = len(self.inventory)
            logger.info(f"成交次数: {fills} 次（演示模拟）")
            logger.info(f"成交策略: 自动再平衡库存，合并YES+NO回USDC")
        else:
            logger.info(f"成交次数: 0 次（完美！）")
        logger.info("")

        # 评分和收益估算
        logger.info(f"累积评分: {self.total_score} 分（30秒演示）")

        # 按这个速度推算
        daily_score = self.total_score * (86400 / 30)  # 推算全天
        estimated_daily_reward = daily_score / 1000000 * 100  # 粗略估算

        logger.info(f"预估每日评分: {daily_score:.0f} 分")
        logger.info(f"预估每日奖励: ${estimated_daily_reward:.2f} USDC")
        logger.info(f"预估月收益: ${estimated_daily_reward * 30:.2f} USDC")
        logger.info(f"预估年化收益率: {(estimated_daily_reward * 365 / total_value * 100):.1f}%")
        logger.info("")

        # 下一步
        logger.info("=" * 70)
        logger.info("🚀 准备好真实运行了吗？")
        logger.info("=" * 70)
        logger.info("")
        logger.info("需要准备：")
        logger.info("  1. Polygon钱包私钥")
        logger.info("  2. 充值USDC到钱包（建议$500-1000）")
        logger.info("  3. 配置.env文件")
        logger.info("  4. 运行: python main.py")
        logger.info("")
        logger.info("查看详细说明: README.md 和 QUICKSTART.md")
        logger.info("=" * 70)


async def main():
    """主函数"""
    demo = DemoMarketMaker()
    try:
        await demo.run_demo()
    except KeyboardInterrupt:
        logger.info("\n\n演示已停止")


if __name__ == "__main__":
    asyncio.run(main())
