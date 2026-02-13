#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""检查钱包余额（支持多种USDC版本）"""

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
    print("Polymarket做市商 - 余额检查（增强版）")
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

    # 检查POL余额（原MATIC）
    print("正在查询余额...")
    print("-" * 70)
    try:
        pol_balance = w3.eth.get_balance(address)
        pol_balance_eth = w3.from_wei(pol_balance, 'ether')
        print(f"POL余额: {pol_balance_eth:.4f} POL (原MATIC)")

        if pol_balance_eth < 0.1:
            print("⚠️  建议：POL余额较低，建议至少0.5 POL用于gas费")
            print("   提示：MATIC已升级为POL，功能相同")
        else:
            print("✅ POL余额充足")
        print()
    except Exception as e:
        print(f"❌ 错误：查询POL余额失败: {e}")
        print()

    # 检查多个USDC版本
    print("正在检查USDC余额（多个版本）...")
    print("-" * 70)

    # USDC合约地址
    usdc_contracts = {
        'USDC (Native)': '0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359',  # 新版原生USDC
        'USDC.e (Bridged)': '0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174',  # 旧版桥接USDC
    }

    # USDC ABI
    usdc_abi = [
        {
            "constant": True,
            "inputs": [{"name": "_owner", "type": "address"}],
            "name": "balanceOf",
            "outputs": [{"name": "balance", "type": "uint256"}],
            "type": "function"
        },
        {
            "constant": True,
            "inputs": [],
            "name": "decimals",
            "outputs": [{"name": "", "type": "uint8"}],
            "type": "function"
        }
    ]

    total_usdc = 0
    found_usdc = False

    for name, contract_address in usdc_contracts.items():
        try:
            usdc_contract = w3.eth.contract(
                address=Web3.to_checksum_address(contract_address),
                abi=usdc_abi
            )

            # 获取余额
            balance = usdc_contract.functions.balanceOf(
                Web3.to_checksum_address(address)
            ).call()

            # 获取小数位数
            try:
                decimals = usdc_contract.functions.decimals().call()
            except:
                decimals = 6  # USDC默认6位

            balance_human = balance / (10 ** decimals)

            print(f"\n{name}:")
            print(f"  合约地址: {contract_address}")
            print(f"  余额: ${balance_human:.2f}")

            if balance_human > 0:
                found_usdc = True
                print(f"  ✅ 找到余额！")

            total_usdc += balance_human

        except Exception as e:
            print(f"\n{name}:")
            print(f"  ❌ 查询失败: {e}")

    print()
    print("=" * 70)
    print(f"总USDC余额: ${total_usdc:.2f}")
    print("=" * 70)
    print()

    # 给出建议
    if not found_usdc:
        print("❌ 未找到任何USDC余额")
        print()
        print("可能的原因：")
        print("  1. 交易还在确认中（检查币安提现状态）")
        print("  2. 提现到了错误的网络")
        print("  3. 提现到了错误的地址")
        print()
        print("请检查：")
        print(f"  1. 币安提现记录（TxHash）")
        print(f"  2. Polygonscan: https://polygonscan.com/address/{address}")
        print(f"  3. 确认选择的是 Polygon 网络（不是 ETH 主网）")
        print()
    elif total_usdc < 200:
        print(f"⚠️  USDC余额不足200")
        print(f"   当前余额: ${total_usdc:.2f}")
        print(f"   建议至少: $500")
        print()
    else:
        print("✅ USDC余额充足！")
        print()
        print("下一步：")
        print("  1. 查看演示: python demo.py")
        print("  2. 估算收益: python scripts/estimate_capital.py")
        print("  3. 开始运行: python main.py")
        print()

    # 提供区块浏览器链接
    print("=" * 70)
    print("区块链浏览器查询：")
    print(f"  Polygonscan: https://polygonscan.com/address/{address}")
    print(f"  Token Holdings: https://polygonscan.com/tokenholdings?a={address}")
    print("=" * 70)

    return True


if __name__ == "__main__":
    try:
        check_configuration()
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
