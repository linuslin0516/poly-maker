"""库存管理模块"""

import logging
from typing import Dict, Any


class InventoryManager:
    """库存管理器"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("PolyMaker.Inventory")

        # 库存缓存
        self.inventory: Dict[str, Dict] = {}

    async def initialize(self):
        """初始化库存管理器"""
        self.logger.info("初始化库存管理器...")

        # TODO: 获取当前持仓
        # await self._fetch_current_inventory()

        self.logger.info("库存管理器初始化完成")

    async def get_inventory(self) -> Dict[str, Dict]:
        """获取当前库存"""
        # TODO: 从链上或API获取实际库存
        # 暂时返回模拟数据
        return self.inventory

    def calculate_imbalance(self, market_id: str) -> float:
        """计算库存失衡度"""
        if market_id not in self.inventory:
            return 0.0

        inv = self.inventory[market_id]
        yes_tokens = inv.get('yes_tokens', 0)
        no_tokens = inv.get('no_tokens', 0)

        total = yes_tokens + no_tokens
        if total == 0:
            return 0.0

        # 失衡度：[-1, 1]，0表示完全平衡
        imbalance = (yes_tokens - no_tokens) / total
        return imbalance

    async def rebalance(self, market_id: str):
        """再平衡库存"""
        self.logger.info(f"开始再平衡市场 {market_id}")

        try:
            inv = self.inventory.get(market_id)
            if not inv:
                return

            yes_tokens = inv.get('yes_tokens', 0)
            no_tokens = inv.get('no_tokens', 0)

            # 如果一侧过多，可以通过以下方式平衡：
            # 1. 合并YES+NO为USDC（如果两侧都有）
            # 2. 调整订单策略，增加多余一侧的卖单

            if yes_tokens > 0 and no_tokens > 0:
                # 合并配对
                mergeable = min(yes_tokens, no_tokens)
                await self._merge_tokens(market_id, mergeable)

        except Exception as e:
            self.logger.error(f"再平衡失败: {e}")

    async def _merge_tokens(self, market_id: str, amount: float):
        """合并YES+NO代币为USDC"""
        self.logger.info(f"合并 {amount} 对YES+NO代币")

        try:
            # TODO: 调用CTF Exchange合并功能
            # await self.ctf_exchange.merge(market_id, amount)

            # 更新库存
            if market_id in self.inventory:
                self.inventory[market_id]['yes_tokens'] -= amount
                self.inventory[market_id]['no_tokens'] -= amount
                self.inventory[market_id]['usdc'] += amount

        except Exception as e:
            self.logger.error(f"合并代币失败: {e}")

    async def auto_merge(self):
        """自动合并所有市场的配对代币"""
        for market_id, inv in self.inventory.items():
            yes_tokens = inv.get('yes_tokens', 0)
            no_tokens = inv.get('no_tokens', 0)

            if yes_tokens > 0 and no_tokens > 0:
                mergeable = min(yes_tokens, no_tokens)
                if mergeable >= 10:  # 最少10个才合并
                    await self._merge_tokens(market_id, mergeable)
