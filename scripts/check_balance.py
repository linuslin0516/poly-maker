#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""检查钱包余额和配置"""

import sys
import io
from pathlib import Path

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

# 修复Windows控制台编码
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import os
from dotenv import load_dotenv
from web3 import Web3

# 加载环境变量
load_dotenv()


def check_configuration():
    """检查配置"""
    print("=" * 70)
    print("Polymarket做市商 - 配置检查")
    print("=" * 70)
    print()

    # 检查私钥
    private_key = os.getenv('PRIVATE_KEY')
    if not private_key:
        print("❌ 错误：未找到PRIVATE_KEY")
        print("   请在.env文件中配置你的钱包私钥")
        print()
        return False

    if not private_key.startswith('0x'):
        print("⚠️  警告：私钥应该以0x开头")
        private_key = '0x' + private_key

    if len(private_key) != 66:
        print("❌ 错误：私钥长度不正确（应该是64个十六进制字符）")
        print(f"   当前长度: {len(private_key)-2}")
        print()
        return False

    print("✅ 私钥格式正确")
    print()

    # 从私钥获取地址
    try:
        account = Web3().eth.account.from_key(private_key)
        address = account.address
        print(f"钱包地址: {address}")
        print()
    except Exception as e:
        print(f"❌ 错误：无法从私钥生成地址: {e}")
        return False

    # 检查RPC配置
    rpc_url = os.getenv('POLYGON_RPC_URL', 'https://polygon-rpc.com')
    print(f"Polygon RPC: {rpc_url}")
    print()

    # 连接到Polygon
    print("正在连接到Polygon网络...")
    try:
        w3 = Web3(Web3.HTTPProvider(rpc_url))
        if not w3.is_connected():
            print("❌ 错误：无法连接到Polygon网络")
            print("   请检查网络连接或更换RPC节点")
            return False
        print("✅ 成功连接到Polygon网络")
        print()
    except Exception as e:
        print(f"❌ 错误：连接失败: {e}")
        return False

    # 检查MATIC余额
    print("正在查询余额...")
    print("-" * 70)
    try:
        matic_balance = w3.eth.get_balance(address)
        matic_balance_eth = w3.from_wei(matic_balance, 'ether')
        print(f"MATIC余额: {matic_balance_eth:.4f} MATIC")

        if matic_balance_eth < 0.1:
            print("⚠️  建议：MATIC余额较低，建议至少0.5 MATIC用于gas费")
        else:
            print("✅ MATIC余额充足")
        print()
    except Exception as e:
        print(f"❌ 错误：查询MATIC余额失败: {e}")
        print()

    # 检查USDC余额
    try:
        # USDC合约地址（Polygon）
        usdc_address = '0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174'

        # USDC ABI（只需要balanceOf方法）
        usdc_abi = [
            {
                "constant": True,
                "inputs": [{"name": "_owner", "type": "address"}],
                "name": "balanceOf",
                "outputs": [{"name": "balance", "type": "uint256"}],
                "type": "function"
            }
        ]

        usdc_contract = w3.eth.contract(
            address=Web3.to_checksum_address(usdc_address),
            abi=usdc_abi
        )

        usdc_balance = usdc_contract.functions.balanceOf(
            Web3.to_checksum_address(address)
        ).call()

        # USDC有6位小数
        usdc_balance_human = usdc_balance / 1e6

        print(f"USDC余额: ${usdc_balance_human:.2f} USDC")

        # 给出建议
        if usdc_balance_human < 100:
            print("❌ USDC余额不足：建议至少$500用于做市")
            print(f"   当前余额: ${usdc_balance_human:.2f}")
            print(f"   需要充值: ${500 - usdc_balance_human:.2f}")
        elif usdc_balance_human < 500:
            print("⚠️  USDC余额偏低：建议至少$500获得更好收益")
            print(f"   当前余额: ${usdc_balance_human:.2f}")
            print(f"   建议充值: ${500 - usdc_balance_human:.2f}")
        else:
            print("✅ USDC余额充足，可以开始运行")

        print()

    except Exception as e:
        print(f"❌ 错误：查询USDC余额失败: {e}")
        print("   请确保钱包地址正确且网络连接正常")
        print()

    # 总结
    print("=" * 70)
    print("配置检查完成")
    print("=" * 70)
    print()

    if usdc_balance_human >= 200:
        print("🎉 你已经准备好了！")
        print()
        print("下一步：")
        print("  1. 查看演示: python demo.py")
        print("  2. 估算收益: python scripts/estimate_capital.py")
        print("  3. 开始运行: python main.py")
    else:
        print("⚠️  还需要准备：")
        print(f"  1. 充值USDC到地址: {address}")
        print(f"     建议金额: $500-1000")
        print("  2. 网络选择: Polygon (不是以太坊主网)")
        print("  3. 充值完成后重新运行此脚本验证")

    print()
    print(f"Polygonscan查询: https://polygonscan.com/address/{address}")
    print("=" * 70)

    return True


if __name__ == "__main__":
    try:
        check_configuration()
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
