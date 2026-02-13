# PolyMaker

**Polymarket Liquidity Rewards Automated Market Maker**

Earn passive USDC rewards by providing liquidity on Polymarket prediction markets — without taking directional risk.

---

## How It Works

PolyMaker places limit orders on both sides of a market's midpoint, far enough away to avoid fills but close enough to earn Polymarket's liquidity reward score.

```
                    Midpoint = $0.50
                         |
    BUY orders           |          SELL orders
                         |
  $0.455  $0.470         |        $0.530  $0.545
    |       |            |          |       |
    ▼       ▼            |          ▼       ▼
  ┌───┐  ┌───┐          |        ┌───┐  ┌───┐
  │B#2│  │B#1│    no fills here   │S#1│  │S#2│
  └───┘  └───┘          |        └───┘  └───┘
    4.5%   3.0%    ◄── spread ──►  3.0%   4.5%
```

**Reward formula:** `S = ((max_spread - your_spread) / max_spread)² × order_size`

- Orders closer to midpoint = exponentially higher score
- Larger orders = linearly higher score
- Sampled once per minute, paid daily at UTC midnight in USDC

---

## Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│                          PolyMaker                                   │
│                                                                      │
│  main.py ──► MarketMaker (async engine)                              │
│                  │                                                   │
│     ┌────────────┼──────────────┬────────────────┐                   │
│     ▼            ▼              ▼                ▼                   │
│ ┌──────────┐ ┌───────────┐ ┌───────────────┐ ┌──────────────┐       │
│ │ Market   │ │ Order     │ │ Inventory     │ │ Risk         │       │
│ │ Data     │ │ Manager   │ │ Manager       │ │ Manager      │       │
│ │ Manager  │ │           │ │               │ │              │       │
│ │          │ │ • create  │ │ • YES/NO      │ │ • price      │       │
│ │ • HTTP   │ │ • cancel  │ │   balance     │ │   limits     │       │
│ │ • WS     │ │ • update  │ │ • merge       │ │ • position   │       │
│ │ • cache  │ │ • track   │ │ • rebalance   │ │   caps       │       │
│ └────┬─────┘ └─────┬─────┘ └──────┬────────┘ │ • emergency  │       │
│      │             │              │           │   cancel     │       │
│      ▼             ▼              ▼           └──────────────┘       │
│ ┌──────────┐ ┌───────────┐ ┌───────────────┐                        │
│ │Gamma API │ │ CLOB API  │ │ CTF Exchange  │                        │
│ │WebSocket │ │py-clob-cli│ │ (on-chain)    │                        │
│ └────┬─────┘ └─────┬─────┘ └──────┬────────┘                        │
│      └─────────────┼──────────────┘                                  │
│                    ▼                                                 │
│          ┌──────────────────┐                                        │
│          │  Polygon Network │                                        │
│          │  (Chain ID: 137) │                                        │
│          └──────────────────┘                                        │
└──────────────────────────────────────────────────────────────────────┘
```

### Async Engine — 4 Concurrent Loops

```
asyncio.gather()
├── Market Selection Loop    (every 10 min)  → score & pick best markets
├── Order Management Loop    (every 90 sec)  → refresh limit orders
├── Inventory Management Loop(every 10 min)  → rebalance YES/NO tokens
└── Monitoring Loop          (every 5 min)   → log system status
```

### Data Flow

```
Gamma API ──HTTP──► Market list, volume, metadata
                         │
                         ▼
                    Market Scoring
                    score = vol×0.3 + liq×0.4 + (1/spread)×0.3
                         │
                         ▼
                   Top N markets selected
                         │
WebSocket ──WS──►  Real-time orderbook
                         │
                         ▼
                   Calculate midpoint
                   Place BUY/SELL orders via CLOB API
                         │
                         ▼
                   Monitor fills → auto rebalance inventory
```

---

## Project Structure

```
poly-maker/
│
├── main.py                     # Entry point — lifecycle & signal handling
├── demo.py                     # Demo mode — simulated data, no real orders
│
├── src/
│   ├── config.py               # Loads .env + config.yaml
│   ├── logger.py               # Rotating file + console logging
│   ├── market_data.py          # Gamma API + WebSocket orderbook
│   ├── market_maker.py         # Core engine — 4 async loops
│   ├── order_manager.py        # CLOB order create / cancel / track
│   ├── inventory_manager.py    # YES/NO token balance & merge
│   └── risk_manager.py         # Price / size / position guards
│
├── scripts/
│   ├── check_balance_fixed.py  # Wallet balance checker (POL + USDC)
│   ├── estimate_capital.py     # Capital requirement calculator
│   └── check_rewards.py        # Query earned rewards
│
├── config.yaml                 # Strategy parameters
├── config_small.yaml           # Low-capital variant ($200)
├── .env                        # Private key & endpoints (git-ignored)
├── .env.example                # Template
├── requirements.txt            # Python dependencies
├── setup_env.bat               # One-click Windows setup
└── venv/                       # Virtual environment
```

---

## Installation

### Prerequisites

- **Python** 3.9+
- **Polygon wallet** with USDC + small amount of POL for gas
- **Windows 10/11**, macOS, or Linux

### Step 1 — Clone & enter project

```bash
cd c:\Users\linus\Desktop\poly-maker
```

### Step 2 — Create virtual environment

```bash
python -m venv venv
```

### Step 3 — Activate virtual environment

**Windows (CMD):**
```bash
venv\Scripts\activate
```

**Windows (PowerShell):**
```powershell
# If you get an execution policy error:
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser

venv\Scripts\Activate.ps1
```

**Git Bash:**
```bash
source venv/Scripts/activate
```

You should see `(venv)` in your prompt:
```
(venv) C:\Users\linus\Desktop\poly-maker>
```

### Step 4 — Install dependencies

```bash
pip install -r requirements.txt
```

This installs 56 packages including `web3`, `py-clob-client`, `aiohttp`, `websockets`, `pandas`, etc.

### Step 5 — Configure environment

```bash
copy .env.example .env
```

Edit `.env` and fill in your private key:

```env
PRIVATE_KEY=0xYOUR_64_CHAR_HEX_PRIVATE_KEY
```

### Step 6 — Verify setup

```bash
python scripts/check_balance_fixed.py
```

### Step 7 — Run

```bash
# Demo mode (safe, no real orders)
python demo.py

# Production (sends real orders!)
python main.py
```

### One-Click Setup (Windows)

Double-click `setup_env.bat` — it handles steps 2-4 automatically.

---

## Configuration

### config.yaml — Strategy Parameters

```yaml
strategy:
  spread_offset: 0.04        # Distance from midpoint (4%)
  order_size_usd: 40         # USD value per order
  orders_per_side: 1         # Orders on each side (buy/sell)
  target_markets: 2          # Number of markets to quote

  max_inventory_imbalance: 0.4   # Trigger rebalance at 40%
  auto_merge: true               # Auto-merge YES+NO → USDC

  max_position_per_market: 100   # Max $100 exposure per market
  emergency_cancel_spread: 0.015 # Cancel all if spread < 1.5%

  order_refresh_interval: 90     # Refresh orders every 90s
```

### .env — Secrets & Endpoints

```env
PRIVATE_KEY=0x...                          # Required

POLYGON_RPC_URL=https://polygon-rpc.com    # Default public RPC
CLOB_API_URL=https://clob.polymarket.com
WS_URL=wss://ws-subscriptions-clob.polymarket.com/ws/market
GAMMA_API_URL=https://gamma-api.polymarket.com
```

### Two Presets

| Preset | File | Capital | Markets | Order Size | Spread |
|--------|------|---------|---------|------------|--------|
| Small  | `config_small.yaml` | $200 | 2 | $40 | 4% |
| Standard | `config.yaml` | $1,000+ | 5 | $50 | 3% |

---

## Screenshots

### 1. Balance Check

```
======================================================================
Polymarket做市商 - 余额检查（增强版）
======================================================================

✅ 私钥格式正确

钱包地址: 0x56148f3382acDA14943D1cC27f49cBB9d586d2Ec

Polygon RPC: https://polygon-rpc.com

正在连接到Polygon网络...
✅ 成功连接到Polygon网络

正在查询余额...
----------------------------------------------------------------------
POL余额: 84.3003 POL (原MATIC)
✅ POL余额充足

正在检查USDC余额（多个版本）...
----------------------------------------------------------------------

USDC (Native):
  合约地址: 0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359
  余额: $199.91
  ✅ 找到余额！

======================================================================
总USDC余额: $199.91
======================================================================
```

### 2. Demo Mode — Market Selection

```
======================================================================
Polymarket流动性奖励做市商 - 演示模式
======================================================================
注意：这是演示模式，使用模拟数据，不会发送真实订单

📊 阶段1：市场选择和评分
----------------------------------------------------------------------
发现 5 个活跃市场：

1. 特朗普赢得2024大选？
   中点: 0.571 | 24h交易量: $43,824 | 点差: 3.64% | 评分: 60716
2. 比特币2026年1月突破10万美元？
   中点: 0.576 | 24h交易量: $6,610  | 点差: 4.67% | 评分: 38797
3. 美联储2026年Q1降息？
   中点: 0.344 | 24h交易量: $47,453 | 点差: 4.65% | 评分: 55805
4. 以太坊超过5000美元？
   中点: 0.563 | 24h交易量: $46,470 | 点差: 2.78% | 评分: 57393
5. 特斯拉股价年底前突破300？
   中点: 0.629 | 24h交易量: $18,898 | 点差: 2.32% | 评分: 51036

✅ 已选择评分最高的 5 个市场进行做市
```

### 3. Demo Mode — Order Placement

```
📝 阶段2：创建挂单
----------------------------------------------------------------------

市场: 特朗普赢得2024大选？
中点价格: $0.5708
  📈 买单 #1: 92股 @ $0.5408 (距中点 3.0%, 价值$50)
  📈 买单 #2: 95股 @ $0.5258 (距中点 4.5%, 价值$50)
  📉 卖单 #1: 83股 @ $0.6008 (距中点 +3.0%, 价值$50)
  📉 卖单 #2: 81股 @ $0.6158 (距中点 +4.5%, 价值$50)

市场: 以太坊超过5000美元？
中点价格: $0.5628
  📈 买单 #1: 94股 @ $0.5328 (距中点 3.0%, 价值$50)
  📈 买单 #2: 97股 @ $0.5178 (距中点 4.5%, 价值$50)
  📉 卖单 #1: 84股 @ $0.5928 (距中点 +3.0%, 价值$50)
  📉 卖单 #2: 82股 @ $0.6078 (距中点 +4.5%, 价值$50)

✅ 成功创建 20 个订单（每市场4个订单）
```

### 4. Demo Mode — Live Monitoring

```
📡 阶段3：实时监控
----------------------------------------------------------------------

⏰ [0s] 系统状态:
  订单: 20个活跃 (买:10 | 卖:10)
  库存: 无持仓（理想状态）
  累积评分: 89 分
  价格示例: 特斯拉股价年底前突破300？... 中点=$0.6251

⏰ [15s] 系统状态:
  订单: 20个活跃 (买:10 | 卖:10)
  ⚠️  卖单被成交：获得50 NO代币 (特斯拉股价年底前突破300？)
  库存: 持有 50 个代币（将自动再平衡）
  累积评分: 357 分

⏰ [25s] 系统状态:
  订单: 20个活跃 (买:10 | 卖:10)
  库存: 持有 50 个代币（将自动再平衡）
  累积评分: 544 分
```

### 5. Demo Mode — Summary

```
======================================================================
📊 运行总结（30秒演示期间）
======================================================================
活跃市场: 5 个
挂单数量: 20 个
挂单总价值: $1000.00 USDC

成交次数: 1 次（演示模拟）
成交策略: 自动再平衡库存，合并YES+NO回USDC

累积评分: 544 分（30秒演示）
预估每日评分: 1566720 分
预估每日奖励: $156.67 USDC
======================================================================
```

### 6. Capital Estimator

```
============================================================
Polymarket做市商资金需求估算
============================================================

配置参数:
  - 目标市场数量: 3
  - 每个订单规模: $50.0 USDC
  - 每侧订单数量: 2
  - 安全缓冲倍数: 1.5x

计算结果:
  - 单市场订单价值: $200.00 USDC
  - 总订单价值: $600.00 USDC
  - **建议准备资金: $900.00 USDC**

收益估算（仅供参考）:
  - 年化5%:  每日$0.12, 每月$3.70
  - 年化10%: 每日$0.25, 每月$7.40
  - 年化15%: 每日$0.37, 每月$11.10
============================================================
```

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Language | Python 3.12 | Core runtime |
| Async | asyncio | Concurrent loop engine |
| Blockchain | Web3.py 7.14, eth-account | Polygon interaction |
| Trading | py-clob-client 0.34 | Polymarket order API |
| Networking | aiohttp, websockets, httpx | HTTP + WebSocket |
| Data | pandas 3.0, numpy 2.4 | Analysis & computation |
| Config | python-dotenv, PyYAML | Env vars + YAML config |
| Logging | logging, colorlog, rich | Console + rotating file logs |
| Network | Polygon PoS (L2) | Low-gas blockchain |
| Token | USDC (Native) | Settlement currency |
| Gas | POL (ex-MATIC) | Transaction fees |

---

## API Endpoints

| API | URL | Protocol |
|-----|-----|----------|
| CLOB (orders) | `https://clob.polymarket.com` | REST |
| Market data | `https://gamma-api.polymarket.com` | REST |
| Orderbook stream | `wss://ws-subscriptions-clob.polymarket.com/ws/market` | WebSocket |
| Polygon RPC | `https://polygon-rpc.com` | JSON-RPC |

---

## Key Algorithms

### Market Scoring

```
score = volume × 0.3 + liquidity × 0.4 + (1 / spread) × 0.3 × 1000
```

Markets are ranked by score; top N are selected for quoting.

### Order Pricing (Gradient Ladder)

```
buy_price[i]  = midpoint - spread_offset × (1 + i × 0.5)
sell_price[i] = midpoint + spread_offset × (1 + i × 0.5)

Example (midpoint=0.50, offset=3%):
  BUY  #1: $0.470  (3.0% from mid)
  BUY  #2: $0.455  (4.5% from mid)
  SELL #1: $0.530  (3.0% from mid)
  SELL #2: $0.545  (4.5% from mid)
```

### Inventory Rebalance

```
imbalance = |YES - NO| / (YES + NO)

If imbalance > 30%:
  1. Merge min(YES, NO) pairs → USDC
  2. Skew new orders toward the overweight side
```

### Liquidity Reward Score

```
S = ((v - s) / v)² × b

v = max_spread (set by Polymarket, typically 5-10%)
s = your actual spread from midpoint
b = order size in shares
```

---

## Risk Controls

| Check | Threshold | Action |
|-------|-----------|--------|
| Order price range | [0.01, 0.99] | Reject order |
| Min order size | 10 shares | Reject order |
| Max orders per market | 10 | Cap orders |
| Spread too narrow | < 1.5% | Emergency cancel all |
| Position per market | $100 max | Stop new orders |
| Inventory imbalance | > 30% | Auto rebalance |

---

## Expected Returns

| Capital | Markets | Spread | Monthly (est.) | APR (est.) |
|---------|---------|--------|----------------|------------|
| $200 | 2 | 4.0% | $1–3 | 8–15% |
| $500 | 3–4 | 3.5% | $5–10 | 10–20% |
| $1,000 | 5 | 3.0% | $10–20 | 12–20% |
| $2,000+ | 6–8 | 2.8% | $20–40 | 15–25% |

> Returns depend on market competition, uptime, and Polymarket's reward pool. These are estimates only.

---

## Commands Reference

```bash
# ── Environment ──
venv\Scripts\activate              # Activate virtualenv (Windows CMD)
source venv/Scripts/activate       # Activate virtualenv (Git Bash)
deactivate                         # Exit virtualenv

# ── Run ──
python demo.py                     # Demo mode (safe, simulated)
python main.py                     # Production (real orders!)
Ctrl+C                             # Graceful shutdown

# ── Tools ──
python scripts/check_balance_fixed.py                      # Check wallet
python scripts/estimate_capital.py --markets 5 --order-size 50   # Estimate capital
python scripts/check_rewards.py                             # View rewards

# ── Config ──
copy config_small.yaml config.yaml   # Switch to $200 preset
notepad .env                         # Edit private key
notepad config.yaml                  # Edit strategy params
```

---

## Disclaimer

This software is provided as-is for educational and experimental purposes. Trading on prediction markets carries risk. You may lose some or all of your deposited funds. Never invest more than you can afford to lose. The authors are not responsible for any financial losses.

---

## License

MIT

---

*Built with Python 3.12 | Web3.py | Polygon L2 | Polymarket CLOB API*
