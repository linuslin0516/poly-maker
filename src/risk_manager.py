"""风险管理模块"""

import logging
from typing import Dict, List, Any


class RiskManager:
    """风险管理器"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("PolyMaker.Risk")

        # 风险限制
        self.max_position_per_market = config['strategy']['max_position_per_market']
        self.emergency_cancel_spread = config['strategy']['emergency_cancel_spread']

    def check_orders(self, market_id: str, orders: List[Dict]) -> bool:
        """检查订单是否符合风险控制要求"""

        # 检查订单数量
        if len(orders) > 10:
            self.logger.warning(f"订单数量过多: {len(orders)}")
            return False

        # 检查订单价格
        for order in orders:
            price = order['price']

            # 价格必须在[0.01, 0.99]范围内
            if price < 0.01 or price > 0.99:
                self.logger.warning(f"订单价格超出范围: {price}")
                return False

            # 检查订单规模
            size = order['size']
            if size < 10:  # 最少10股
                self.logger.warning(f"订单规模过小: {size}")
                return False

        return True

    def should_emergency_cancel(self, market_data: Dict) -> bool:
        """检查是否应该紧急撤单"""
        spread = market_data.get('spread', 1)

        # 如果市场点差过小，可能意味着大量成交即将发生
        if spread < self.emergency_cancel_spread:
            self.logger.warning(
                f"市场点差过小 ({spread:.4f})，建议紧急撤单"
            )
            return True

        return False

    def calculate_position_risk(self, inventory: Dict) -> float:
        """计算持仓风险分数"""
        # 简化实现：基于库存失衡度
        total_risk = 0.0

        for market_id, inv in inventory.items():
            yes_tokens = inv.get('yes_tokens', 0)
            no_tokens = inv.get('no_tokens', 0)
            total = yes_tokens + no_tokens

            if total > 0:
                imbalance = abs(yes_tokens - no_tokens) / total
                total_risk += imbalance

        return total_risk
