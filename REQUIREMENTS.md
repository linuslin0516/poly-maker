# 真实运行所需信息清单

## 📋 你需要准备的信息

### 1. 钱包私钥（必需）

**什么是私钥？**
- 以太坊钱包的私钥，格式为 `0x` 开头的64位十六进制字符串
- 例如：`0xabcdef1234567890abcdef1234567890abcdef1234567890abcdef1234567890`

**如何获取？**

#### 使用 MetaMask：
1. 打开MetaMask扩展
2. 点击右上角三个点 → 账户详情
3. 点击"导出私钥"
4. 输入密码确认
5. 复制显示的私钥

#### 使用其他钱包：
- Trust Wallet：设置 → 安全 → 导出私钥
- 硬件钱包（Ledger/Trezor）：需要通过特定工具导出

**⚠️ 安全警告：**
- 私钥=钱包控制权，绝不要分享给任何人
- 不要通过网络传输私钥
- 建议使用全新钱包专门用于做市
- 定期备份私钥到安全位置

---

### 2. USDC资金（必需）

**需要多少？**

根据你的策略配置：

| 策略类型 | 建议资金 | 市场数 | 订单规模 | 预期月收益 |
|---------|---------|--------|----------|-----------|
| 测试    | $200-300 | 2-3    | $30-40   | $2-4      |
| 保守    | $500-800 | 3-4    | $40-50   | $6-10     |
| 标准    | $1,000   | 5      | $50      | $10-15    |
| 积极    | $2,000+  | 6-8    | $70-100  | $25-40    |

**如何获得USDC？**

1. **购买USDC**
   - 在交易所购买：Coinbase, Binance, Kraken等
   - 选择Polygon网络提现（费用最低）

2. **跨链桥接**
   - 如果你的USDC在以太坊主网
   - 使用官方桥：https://wallet.polygon.technology/bridge
   - 或使用第三方桥：Hop, Across等

3. **充值到钱包**
   - 确保是 **Polygon网络**
   - 合约地址：`0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174`（USDC on Polygon）
   - 检查余额：https://polygonscan.com/address/你的地址

**验证步骤：**
```python
# 运行验证脚本检查余额
python scripts/check_balance.py
```

---

### 3. 少量MATIC（可选但推荐）

**为什么需要？**
- 虽然Polymarket订单免Gas费
- 但某些链上操作可能需要MATIC
- 例如：合并代币、授权合约

**需要多少？**
- 建议：0.5-1 MATIC（约$0.3-0.6）
- 足够几百次交易

**如何获得？**
- 与USDC一起从交易所提现
- 或使用Polygon水龙头（免费少量）

---

### 4. RPC节点（可选）

**默认使用公共节点**
系统默认配置了公共RPC：
```
https://polygon-rpc.com
```

**如果你想使用私有节点（更快更稳定）：**

#### 选项A：Alchemy（推荐）
1. 注册：https://www.alchemy.com/
2. 创建Polygon应用
3. 获取RPC URL
4. 在 `.env` 中设置：
   ```
   POLYGON_RPC_URL=https://polygon-mainnet.g.alchemy.com/v2/你的API密钥
   ```

#### 选项B：Infura
1. 注册：https://infura.io/
2. 创建Polygon项目
3. 获取endpoint
4. 在 `.env` 中配置

#### 选项C：QuickNode
- 更贵但更快
- https://www.quicknode.com/

**免费配额：**
- Alchemy：每天300M请求
- Infura：每天100K请求
- 对于我们的用例，免费配额完全足够

---

### 5. 服务器/VPS（推荐）

**为什么需要？**
- 系统需要24/7运行
- 本地电脑关机会停止运行
- 网络稳定性影响收益

**推荐服务商：**

#### 便宜选项（$5-10/月）：
- **DigitalOcean**：$6/月 Droplet
  - 注册：https://www.digitalocean.com/
  - 配置：1 vCPU, 1GB RAM即可

- **Vultr**：$5/月
  - https://www.vultr.com/

- **Linode**：$5/月
  - https://www.linode.com/

#### 免费选项（适合测试）：
- **Oracle Cloud**：永久免费层
  - 2个虚拟机（AMD）
  - 配置足够运行我们的系统

- **Google Cloud**：$300免费额度（90天）

**配置要求：**
- CPU：1核心
- RAM：512MB（最低），1GB（推荐）
- 存储：10GB
- 系统：Ubuntu 22.04 LTS

**本地运行？**
如果你的电脑能24/7开着，也可以本地运行：
- Windows 10/11
- macOS
- Linux

---

## 🔧 配置步骤

### 步骤1：克隆项目
```bash
cd c:\Users\linus\Desktop\poly-maker
```

### 步骤2：安装依赖
```bash
pip install -r requirements.txt
```

### 步骤3：配置环境变量
```bash
# 复制模板
cp .env.example .env

# 编辑.env
notepad .env
```

填入：
```env
# 你的钱包私钥（必需）
PRIVATE_KEY=0x你的私钥

# Polygon RPC（可选，默认使用公共节点）
POLYGON_RPC_URL=https://polygon-rpc.com

# 其他保持默认即可
```

### 步骤4：调整策略参数
编辑 `config.yaml`：
```yaml
strategy:
  spread_offset: 0.035      # 3.5%点差（保守）
  order_size_usd: 50        # 每单$50
  target_markets: 5         # 5个市场
```

### 步骤5：测试连接
```bash
# 检查钱包余额
python scripts/check_balance.py

# 估算资金需求
python scripts/estimate_capital.py
```

### 步骤6：运行演示
```bash
# 先运行演示模式看看效果
python demo.py
```

### 步骤7：真实运行
```bash
# 启动做市商
python main.py
```

---

## ✅ 检查清单

在真实运行前，确保：

- [ ] 已导出钱包私钥
- [ ] 钱包已充值足够USDC（建议$500+）
- [ ] 已配置 `.env` 文件
- [ ] 已调整 `config.yaml` 参数
- [ ] 已运行演示模式了解系统
- [ ] 已运行余额检查脚本
- [ ] 理解风险和收益预期
- [ ] 准备好24/7运行环境

---

## 🚨 风险提示

1. **资金风险**
   - 订单可能被成交，导致持仓
   - 市场波动可能产生浮亏
   - 智能合约风险

2. **技术风险**
   - 网络中断可能错过最优挂单时机
   - 代码bug可能导致意外行为
   - API限流可能影响运行

3. **收益不确定性**
   - 奖励取决于市场竞争
   - Polymarket可能调整奖励规则
   - 实际收益可能低于预期

**建议：**
- 从小资金开始测试（$200-500）
- 运行至少7天观察效果
- 根据实际情况调整策略
- 不要投入超过你能承受损失的资金

---

## 📞 获取帮助

**遇到问题？**

1. 检查日志文件：`logs/polymaker_*.log`
2. 查看文档：
   - [QUICKSTART.md](QUICKSTART.md) - 快速开始
   - [SETUP.md](SETUP.md) - 详细设置
   - [STRATEGY.md](STRATEGY.md) - 策略说明
3. Polymarket官方支持：support@polymarket.com
4. 社区Discord：https://discord.gg/polymarket

---

## 💡 下一步

准备好所有信息后：

```bash
# 1. 运行演示看效果
python demo.py

# 2. 检查余额
python scripts/check_balance.py

# 3. 估算资金
python scripts/estimate_capital.py --markets 5 --order-size 50

# 4. 开始运行！
python main.py
```

祝你运行顺利，收益满满！🚀
