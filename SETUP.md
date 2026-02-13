# 详细设置指南

## 1. 环境准备

### 安装Python
确保已安装Python 3.9或更高版本：
```bash
python --version
```

### 安装依赖
```bash
pip install -r requirements.txt
```

## 2. 获取API密钥和私钥

### 创建钱包
1. 使用MetaMask或其他钱包创建以太坊地址
2. 导出私钥（**注意安全，不要泄露**）

### 切换到Polygon网络
- 网络名称: Polygon Mainnet
- RPC URL: https://polygon-rpc.com
- Chain ID: 137
- 符号: MATIC
- 区块浏览器: https://polygonscan.com

### 充值USDC
1. 将USDC转入你的钱包地址（Polygon链上）
2. **建议起步资金**：500-1000 USDC

## 3. 配置环境变量

```bash
# 复制示例文件
cp .env.example .env

# 编辑.env文件
nano .env  # 或使用你喜欢的编辑器
```

填写以下内容：
```bash
PRIVATE_KEY=0x你的私钥（不要泄露！）
```

## 4. 调整策略参数

编辑 `config.yaml`：

```yaml
strategy:
  # 关键参数：点差偏移（避免成交）
  spread_offset: 0.03  # 3%距离中点

  # 订单规模
  order_size_usd: 50   # 每个订单50 USDC

  # 同时做市几个市场
  target_markets: 5
```

### 参数建议

| 资金量 | target_markets | order_size_usd | spread_offset |
|--------|----------------|----------------|---------------|
| $500   | 3-4            | $40-50         | 3-4%          |
| $1000  | 5-6            | $50-70         | 3%            |
| $2000+ | 8-10           | $70-100        | 2.5-3%        |

## 5. 测试运行

### 干运行模式（推荐首次使用）
```bash
# TODO: 添加dry-run模式
python main.py --dry-run
```

### 正式运行
```bash
python main.py
```

## 6. 监控

### 实时日志
```bash
tail -f logs/polymaker_*.log
```

### 检查持仓
```bash
# TODO: 添加查询脚本
python scripts/check_inventory.py
```

## 7. 安全建议

1. **私钥安全**
   - 不要将私钥提交到git
   - 使用硬件钱包（Ledger/Trezor）
   - 定期轮换API密钥

2. **资金安全**
   - 从小资金开始测试
   - 设置合理的风险限制
   - 定期提取收益

3. **运行安全**
   - 使用VPS运行（稳定网络）
   - 设置监控告警
   - 定期备份配置

## 8. 常见问题

### Q: 订单被成交了怎么办？
A: 这是正常现象。系统会自动再平衡库存，通过合并YES+NO代币回USDC。你可以调大 `spread_offset` 参数降低成交概率。

### Q: 需要多少资金才有意义？
A: 建议至少$500-1000 USDC。资金太少可能每日奖励不到$1（最低支付门槛）。

### Q: 收益率大概多少？
A: 根据市场活跃度不同，通常年化5-15%。具体取决于：
- 你的挂单规模
- 市场竞争程度
- 点差设置

### Q: 需要一直运行吗？
A: 是的。奖励基于每分钟随机采样，运行时间越长累积越多。建议使用VPS 24/7运行。

### Q: 成交了会亏损吗？
A: 可能会。如果市场价格大幅波动，你的持仓可能产生浮亏。建议：
- 设置较大的点差偏移
- 及时再平衡库存
- 避免在高波动性市场做市

## 9. 进阶优化

### 选择最佳市场
- 高流动性市场（交易量大）
- 中等点差市场（2-5%）
- 避免即将结束的市场

### 动态调整点差
根据市场波动性动态调整 `spread_offset`

### 多账户运行
使用多个钱包地址分散风险

## 10. 获取帮助

- Polymarket官方文档：https://docs.polymarket.com
- Discord社区：https://discord.gg/polymarket
- 邮件支持：support@polymarket.com
