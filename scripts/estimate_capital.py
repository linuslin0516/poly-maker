#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""资金需求估算工具"""

import sys
import io

# 修复Windows控制台编码问题
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def estimate_capital(
    num_markets: int = 5,
    order_size_usd: float = 50,
    orders_per_side: int = 2,
    safety_buffer: float = 1.5
):
    """
    估算所需资金

    参数:
        num_markets: 同时做市市场数量
        order_size_usd: 每个订单规模（USDC）
        orders_per_side: 每侧订单数量
        safety_buffer: 安全缓冲倍数
    """

    # 每个市场的订单价值
    per_market = order_size_usd * orders_per_side * 2  # 买卖两侧

    # 总订单价值
    total_orders = per_market * num_markets

    # 加上安全缓冲（应对成交和库存管理）
    required_capital = total_orders * safety_buffer

    print("=" * 60)
    print("Polymarket做市商资金需求估算")
    print("=" * 60)
    print(f"\n配置参数:")
    print(f"  - 目标市场数量: {num_markets}")
    print(f"  - 每个订单规模: ${order_size_usd} USDC")
    print(f"  - 每侧订单数量: {orders_per_side}")
    print(f"  - 安全缓冲倍数: {safety_buffer}x")

    print(f"\n计算结果:")
    print(f"  - 单市场订单价值: ${per_market:.2f} USDC")
    print(f"  - 总订单价值: ${total_orders:.2f} USDC")
    print(f"  - **建议准备资金: ${required_capital:.2f} USDC**")

    print(f"\n收益估算（仅供参考）:")

    # 假设不同的年化收益率
    for apr in [5, 10, 15]:
        daily_return = required_capital * (apr / 100) / 365
        monthly_return = daily_return * 30
        print(f"  - 年化{apr}%: 每日${daily_return:.2f}, 每月${monthly_return:.2f}")

    print("\n" + "=" * 60)
    print("注意事项:")
    print("  1. 实际收益取决于市场竞争和挂单质量")
    print("  2. 订单可能被成交，需要资金应对库存管理")
    print("  3. 建议从小资金开始测试策略")
    print("  4. 最低支付门槛: $1 USDC/天")
    print("=" * 60)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="估算做市商所需资金")
    parser.add_argument("--markets", type=int, default=5, help="同时做市市场数量")
    parser.add_argument("--order-size", type=float, default=50, help="每个订单规模（USDC）")
    parser.add_argument("--orders-per-side", type=int, default=2, help="每侧订单数量")
    parser.add_argument("--buffer", type=float, default=1.5, help="安全缓冲倍数")

    args = parser.parse_args()

    estimate_capital(
        num_markets=args.markets,
        order_size_usd=args.order_size,
        orders_per_side=args.orders_per_side,
        safety_buffer=args.buffer
    )
