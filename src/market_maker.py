"""Polymarket做市商核心逻辑"""

import asyncio
import logging
from typing import Dict, List, Any
from datetime import datetime, timedelta

from src.market_data import MarketDataManager
from src.order_manager import OrderManager
from src.inventory_manager import InventoryManager
from src.risk_manager import RiskManager


class PolymarketMaker:
    """Polymarket流动性奖励做市商"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("PolyMaker")

        # 初始化各个管理器
        self.market_data = MarketDataManager(config)
        self.order_manager = OrderManager(config)
        self.inventory_manager = InventoryManager(config)
        self.risk_manager = RiskManager(config)

        # 状态
        self.active_markets: List[str] = []
        self.running = False
        self.last_rebalance = datetime.now()

    async def initialize(self):
        """初始化做市商"""
        self.logger.info("初始化做市商组件...")

        # 初始化市场数据连接
        await self.market_data.connect()

        # 初始化订单管理器
        await self.order_manager.initialize()

        # 初始化库存管理器
        await self.inventory_manager.initialize()

        self.logger.info("做市商组件初始化完成")

    async def run(self):
        """运行做市商主循环"""
        self.running = True

        # 启动任务
        tasks = [
            asyncio.create_task(self._market_selection_loop()),
            asyncio.create_task(self._order_management_loop()),
            asyncio.create_task(self._inventory_management_loop()),
            asyncio.create_task(self._monitoring_loop()),
        ]

        try:
            await asyncio.gather(*tasks)
        except Exception as e:
            self.logger.error(f"主循环错误: {e}", exc_info=True)
            self.running = False

    async def _market_selection_loop(self):
        """市场选择循环"""
        while self.running:
            try:
                # 获取活跃市场
                markets = await self.market_data.get_active_markets()

                # 评分并选择最佳市场
                scored_markets = self._score_markets(markets)
                target_count = self.config['strategy']['target_markets']
                self.active_markets = [m['id'] for m in scored_markets[:target_count]]

                self.logger.info(f"已选择 {len(self.active_markets)} 个市场进行做市")

                # 订阅市场数据
                for market_id in self.active_markets:
                    await self.market_data.subscribe_market(market_id)

                # 每10分钟重新评估市场
                await asyncio.sleep(600)

            except Exception as e:
                self.logger.error(f"市场选择错误: {e}")
                await asyncio.sleep(60)

    async def _order_management_loop(self):
        """订单管理循环"""
        while self.running:
            try:
                for market_id in self.active_markets:
                    # 获取市场数据
                    market_data = await self.market_data.get_market_data(market_id)
                    if not market_data:
                        continue

                    # 计算目标订单
                    target_orders = self._calculate_target_orders(market_id, market_data)

                    # 风险检查
                    if not self.risk_manager.check_orders(market_id, target_orders):
                        self.logger.warning(f"市场 {market_id} 订单未通过风险检查，跳过")
                        continue

                    # 更新订单
                    await self.order_manager.update_orders(market_id, target_orders)

                # 订单刷新间隔
                refresh_interval = self.config['strategy']['order_refresh_interval']
                await asyncio.sleep(refresh_interval)

            except Exception as e:
                self.logger.error(f"订单管理错误: {e}")
                await asyncio.sleep(30)

    async def _inventory_management_loop(self):
        """库存管理循环"""
        while self.running:
            try:
                # 检查库存失衡
                inventory = await self.inventory_manager.get_inventory()

                for market_id in self.active_markets:
                    if market_id not in inventory:
                        continue

                    imbalance = self.inventory_manager.calculate_imbalance(market_id)
                    threshold = self.config['strategy']['rebalance_threshold']

                    if abs(imbalance) > threshold:
                        self.logger.info(f"市场 {market_id} 库存失衡 {imbalance:.2%}，开始再平衡")
                        await self.inventory_manager.rebalance(market_id)

                # 自动合并YES+NO为USDC
                if self.config['strategy']['auto_merge']:
                    await self.inventory_manager.auto_merge()

                # 库存检查间隔
                check_interval = self.config['strategy']['inventory_check_interval']
                await asyncio.sleep(check_interval)

            except Exception as e:
                self.logger.error(f"库存管理错误: {e}")
                await asyncio.sleep(60)

    async def _monitoring_loop(self):
        """监控循环"""
        while self.running:
            try:
                # 输出状态摘要
                await self._log_status()

                # 每5分钟输出一次
                await asyncio.sleep(300)

            except Exception as e:
                self.logger.error(f"监控错误: {e}")
                await asyncio.sleep(60)

    def _score_markets(self, markets: List[Dict]) -> List[Dict]:
        """为市场评分并排序"""
        weights = self.config['market_scoring']

        for market in markets:
            score = 0
            score += market.get('volume_24h', 0) * weights['volume_weight']
            score += market.get('liquidity', 0) * weights['liquidity_weight']
            score += (1 / max(market.get('spread', 1), 0.01)) * weights['spread_weight']
            market['score'] = score

        return sorted(markets, key=lambda x: x['score'], reverse=True)

    def _calculate_target_orders(self, market_id: str, market_data: Dict) -> List[Dict]:
        """计算目标订单"""
        midpoint = market_data['midpoint']
        spread_offset = self.config['strategy']['spread_offset']
        order_size = self.config['strategy']['order_size_usd']
        orders_per_side = self.config['strategy']['orders_per_side']

        target_orders = []

        # 买单（低于中点）
        for i in range(orders_per_side):
            offset = spread_offset * (1 + i * 0.5)  # 梯度挂单
            price = max(0.01, midpoint - offset)
            target_orders.append({
                'side': 'BUY',
                'price': price,
                'size': order_size / price,  # 转换为股数
                'type': 'GTC'
            })

        # 卖单（高于中点）
        for i in range(orders_per_side):
            offset = spread_offset * (1 + i * 0.5)
            price = min(0.99, midpoint + offset)
            target_orders.append({
                'side': 'SELL',
                'price': price,
                'size': order_size / price,
                'type': 'GTC'
            })

        return target_orders

    async def _log_status(self):
        """记录当前状态"""
        self.logger.info("-" * 60)
        self.logger.info(f"活跃市场数: {len(self.active_markets)}")

        # 订单统计
        order_stats = await self.order_manager.get_stats()
        self.logger.info(f"总订单数: {order_stats['total_orders']}")
        self.logger.info(f"买单/卖单: {order_stats['buy_orders']}/{order_stats['sell_orders']}")

        # 库存统计
        inventory = await self.inventory_manager.get_inventory()
        total_value = sum(inv['value_usd'] for inv in inventory.values())
        self.logger.info(f"总持仓价值: ${total_value:.2f} USDC")

        self.logger.info("-" * 60)

    async def shutdown(self):
        """关闭做市商"""
        self.logger.info("正在关闭做市商...")
        self.running = False

        # 取消所有订单
        await self.order_manager.cancel_all_orders()

        # 断开连接
        await self.market_data.disconnect()

        self.logger.info("做市商已关闭")
