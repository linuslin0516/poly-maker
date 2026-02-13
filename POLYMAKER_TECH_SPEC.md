# PolyMaker - Polymarket 流动性獎勵自動化做市商

---

## 專案概述

PolyMaker 是一套基於 Python 開發的 Polymarket 預測市場自動化做市商系統。
核心策略：通過在預測市場中掛雙向限價單，賺取每日 USDC 流動性獎勵，同時避免訂單被成交。

---

## 技術架構總覽

```
┌─────────────────────────────────────────────────────────────────┐
│                        PolyMaker 系統                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  main.py  ──→  MarketMaker (核心引擎)                           │
│                    │                                            │
│       ┌────────────┼────────────┬──────────────┐                │
│       ▼            ▼            ▼              ▼                │
│  MarketData   OrderManager  Inventory     RiskManager           │
│  Manager      Manager       Manager       (風險控制)            │
│  (市場數據)    (訂單管理)    (庫存管理)                          │
│       │            │            │                               │
│       ▼            ▼            ▼                               │
│  ┌─────────┐ ┌──────────┐ ┌──────────┐                         │
│  │Gamma API│ │ CLOB API │ │CTF Token │                         │
│  │WebSocket│ │py-clob   │ │Exchange  │                         │
│  └─────────┘ └──────────┘ └──────────┘                         │
│       │            │            │                               │
│       └────────────┼────────────┘                               │
│                    ▼                                            │
│            Polygon 區塊鏈 (L2)                                  │
│            Polymarket 預測市場                                   │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 技術棧

### 核心語言與運行環境

| 技術 | 版本 | 用途 |
|------|------|------|
| **Python** | 3.12 | 核心開發語言 |
| **asyncio** | 內建 | 異步並發框架，驅動所有循環任務 |
| **venv** | 內建 | 虛擬環境隔離依賴 |

### 區塊鏈交互

| 庫 | 版本 | 用途 |
|-----|------|------|
| **web3.py** | 7.14.0 | 與 Polygon 網路交互（查餘額、合約調用） |
| **eth-account** | 0.13.7 | 錢包私鑰管理、交易簽名 |
| **py-clob-client** | 0.34.5 | Polymarket 官方 Python 客戶端（訂單 API） |
| **py-order-utils** | 0.3.2 | 訂單構建工具 |
| **py-builder-signing-sdk** | 0.0.2 | 訂單簽名 SDK |
| **pycryptodome** | 3.23.0 | 加密算法庫 |

### 網路通信

| 庫 | 版本 | 用途 |
|-----|------|------|
| **aiohttp** | 3.13.3 | 異步 HTTP 客戶端（Gamma API 市場數據） |
| **websockets** | 15.0.1 | WebSocket 實時訂閱（訂單簿推送） |
| **httpx** | 0.28.1 | HTTP/2 客戶端（CLOB API 通信） |
| **requests** | 2.32.5 | 同步 HTTP 請求（備用） |

### 數據處理

| 庫 | 版本 | 用途 |
|-----|------|------|
| **pandas** | 3.0.0 | 市場數據分析、收益統計 |
| **numpy** | 2.4.1 | 數值計算（評分、點差計算） |
| **pydantic** | 2.12.5 | 數據模型驗證（Web3 依賴） |

### 配置管理

| 庫 | 版本 | 用途 |
|-----|------|------|
| **python-dotenv** | 1.2.1 | 載入 `.env` 環境變數（私鑰等敏感資訊） |
| **PyYAML** | 6.0.3 | 解析 `config.yaml` 策略配置 |

### 日誌與監控

| 庫 | 版本 | 用途 |
|-----|------|------|
| **logging** | 內建 | 結構化日誌框架 |
| **RotatingFileHandler** | 內建 | 日誌檔案輪轉（10MB/檔，保留5份） |
| **colorlog** | 6.10.1 | 終端彩色日誌輸出 |
| **rich** | 14.3.1 | 富文本輸出（表格、進度條） |

### 工具與輔助

| 庫 | 版本 | 用途 |
|-----|------|------|
| **python-dateutil** | 2.9.0 | 時間處理（UTC 轉換） |
| **pywin32** | 311 | Windows 系統交互 |

---

## 區塊鏈與協議

| 項目 | 詳情 |
|------|------|
| **區塊鏈網路** | Polygon (PoS L2)，Chain ID: 137 |
| **原生代幣** | POL（原 MATIC），用於 gas 費 |
| **交易代幣** | USDC Native (`0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359`) |
| **備用代幣** | USDC.e Bridged (`0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174`) |
| **交易協議** | Polymarket CLOB（中央限價訂單簿） |
| **代幣標準** | CTF (Conditional Token Framework)，YES/NO 二元結果代幣 |
| **RPC 節點** | `https://polygon-rpc.com`（公共節點） |

---

## 外部 API 端點

| API | URL | 用途 |
|-----|-----|------|
| **CLOB REST API** | `https://clob.polymarket.com` | 訂單創建、取消、查詢 |
| **WebSocket** | `wss://ws-subscriptions-clob.polymarket.com/ws/market` | 實時訂單簿推送 |
| **Gamma API** | `https://gamma-api.polymarket.com` | 市場列表、元數據、交易量 |
| **Polygon RPC** | `https://polygon-rpc.com` | 鏈上餘額查詢、合約調用 |

---

## 專案結構

```
poly-maker/
│
├── 核心程式
│   ├── main.py                    # 主程式入口（異步生命週期管理）
│   └── demo.py                    # 演示模式（模擬數據，無需私鑰）
│
├── src/                           # 核心模組
│   ├── __init__.py                # 套件初始化
│   ├── config.py                  # 配置載入與驗證
│   ├── logger.py                  # 日誌系統（控制台+檔案輪轉）
│   ├── market_data.py             # 市場數據（Gamma API + WebSocket）
│   ├── market_maker.py            # 做市商核心邏輯（4個並發循環）
│   ├── order_manager.py           # 訂單管理（CLOB API 集成）
│   ├── inventory_manager.py       # 庫存管理（YES/NO 代幣平衡）
│   └── risk_manager.py            # 風險控制（價格/規模/持倉限制）
│
├── scripts/                       # 工具腳本
│   ├── check_balance.py           # 錢包餘額檢查（原始版）
│   ├── check_balance_fixed.py     # 錢包餘額檢查（增強版，支持多 USDC）
│   ├── check_rewards.py           # 流動性獎勵查詢
│   └── estimate_capital.py        # 資金需求估算
│
├── 配置檔案
│   ├── config.yaml                # 策略參數配置
│   ├── config_small.yaml          # 小資金版本（$200）
│   ├── .env                       # 環境變數（私鑰、API 端點）
│   └── .env.example               # 環境變數模板
│
├── 依賴管理
│   ├── requirements.txt           # Python 依賴列表（56 個套件）
│   ├── setup_env.bat              # Windows 自動化安裝腳本
│   └── venv/                      # Python 虛擬環境
│
├── 文件
│   ├── README.md                  # 專案介紹
│   ├── QUICKSTART.md              # 5 分鐘快速開始
│   ├── INSTALL.md                 # 安裝步驟
│   ├── SETUP.md                   # 詳細設置
│   ├── ARCHITECTURE.md            # 架構說明
│   ├── STRATEGY.md                # 策略深度解析
│   ├── CURRENT_STATUS.md          # 專案狀態
│   ├── REQUIREMENTS.md            # 需求文件
│   ├── GET_POL_GUIDE.md           # POL 代幣獲取指南
│   ├── SETUP_FOR_200USD.md        # 小資金版本指南
│   ├── HOW_TO_USE.txt             # 使用說明
│   └── TECHNICAL_SUMMARY.md       # 技術總結（本文件）
│
├── logs/                          # 日誌輸出目錄
│   └── polymaker_YYYYMMDD.log     # 每日日誌檔案
│
└── .gitignore                     # Git 忽略配置
```

---

## 核心模組詳解

### 1. MarketMaker（做市商核心引擎）

**檔案**：`src/market_maker.py`

運行 4 個並發異步任務：

```
┌───────────────────────────────────────────────┐
│              asyncio.gather()                 │
│                                               │
│  ┌─────────────┐  ┌─────────────────────┐     │
│  │ 市場選擇循環 │  │  訂單管理循環        │     │
│  │ 每 10 分鐘   │  │  每 90 秒            │     │
│  │              │  │                     │     │
│  │ • 獲取市場   │  │ • 獲取中點價格       │     │
│  │ • 評分排名   │  │ • 計算目標訂單       │     │
│  │ • 訂閱推送   │  │ • 風險檢查           │     │
│  └─────────────┘  │ • 執行訂單更新       │     │
│                   └─────────────────────┘     │
│  ┌─────────────┐  ┌─────────────────────┐     │
│  │ 庫存管理循環 │  │  監控循環            │     │
│  │ 每 10 分鐘   │  │  每 5 分鐘           │     │
│  │              │  │                     │     │
│  │ • 計算失衡度 │  │ • 輸出系統狀態       │     │
│  │ • 自動合併   │  │ • 記錄日誌           │     │
│  │ • 再平衡     │  │                     │     │
│  └─────────────┘  └─────────────────────┘     │
└───────────────────────────────────────────────┘
```

### 2. 市場評分算法

```
score = volume × 0.3 + liquidity × 0.4 + (1/spread) × 0.3 × 1000

範例：
  市場A: volume=50000, liquidity=80000, spread=2%
  score = 50000×0.3 + 80000×0.4 + (1/0.02)×0.3×1000
        = 15000 + 32000 + 15000 = 62000 ← 選中

  市場B: volume=10000, liquidity=20000, spread=5%
  score = 10000×0.3 + 20000×0.4 + (1/0.05)×0.3×1000
        = 3000 + 8000 + 6000 = 17000
```

### 3. 訂單價格計算

```
中點價格 = (best_bid + best_ask) / 2

買單價格 = midpoint - (spread_offset × (1 + i × 0.5))
賣單價格 = midpoint + (spread_offset × (1 + i × 0.5))

範例（中點=0.50, 點差偏移=3%）：
  買單 #1: 0.50 - 0.03 = 0.47    （距中點 3.0%）
  買單 #2: 0.50 - 0.045 = 0.455  （距中點 4.5%）
  賣單 #1: 0.50 + 0.03 = 0.53    （距中點 3.0%）
  賣單 #2: 0.50 + 0.045 = 0.545  （距中點 4.5%）
```

### 4. 庫存再平衡邏輯

```
失衡度 = |YES - NO| / (YES + NO)

當失衡度 > 30%：
  1. 合併 min(YES, NO) 對代幣為 USDC
  2. 調整訂單傾斜（多出的一側增加賣單）

範例：
  持倉: YES=100, NO=30
  失衡度: |100-30|/(100+30) = 54% > 30%

  操作：
  → 合併 30 對 YES+NO = 30 USDC
  → 結果: YES=70, NO=0, USDC=+30
  → 調整: 減少 YES 買單，增加 YES 賣單
```

### 5. 流動性獎勵評分公式

```
S(v, s) = ((v - s) / v)² × b

其中：
  v = max_spread（市場設定的最大點差，通常 5-10%）
  s = 你的實際點差（訂單距中點的距離）
  b = 訂單規模（股數）

範例（max_spread=5%, 實際點差=3%, 規模=100股）：
  S = ((0.05 - 0.03) / 0.05)² × 100
    = (0.4)² × 100
    = 0.16 × 100
    = 16 分

評分規則：
  • 每分鐘隨機抽樣一次
  • 每日 UTC 午夜結算
  • 最低支付門檻：$1 USDC/天
  • 獎勵直接發放到 Polygon 錢包
```

---

## 配置參數說明

### 策略參數（config.yaml）

```yaml
strategy:
  # ── 點差控制 ──
  spread_offset: 0.04         # 掛單距中點的偏移量（4%）
  min_spread: 0.03            # 最小允許點差
  max_spread: 0.08            # 最大允許點差

  # ── 訂單規模 ──
  order_size_usd: 40          # 每個訂單的 USDC 價值
  min_order_size: 50          # 最小訂單股數
  orders_per_side: 1          # 每側（買/賣）訂單數量

  # ── 市場選擇 ──
  target_markets: 2           # 同時做市的市場數量
  min_volume_24h: 5000        # 最低 24h 交易量篩選

  # ── 庫存管理 ──
  max_inventory_imbalance: 0.4  # 最大庫存失衡度（40%）
  rebalance_threshold: 0.3     # 觸發再平衡的閾值（30%）
  auto_merge: true             # 自動合併 YES+NO 代幣

  # ── 風險控制 ──
  max_position_per_market: 100  # 單市場最大持倉 USD
  emergency_cancel_spread: 0.015 # 點差<1.5%時緊急撤單

  # ── 刷新頻率 ──
  order_refresh_interval: 90   # 訂單更新間隔（秒）
  market_data_update: 10       # 市場數據更新間隔（秒）
  inventory_check_interval: 600 # 庫存檢查間隔（秒）
```

### 環境變數（.env）

```bash
# 必需
PRIVATE_KEY=0x...             # Polygon 錢包私鑰

# 網路端點（有默認值）
POLYGON_RPC_URL=https://polygon-rpc.com
CLOB_API_URL=https://clob.polymarket.com
WS_URL=wss://ws-subscriptions-clob.polymarket.com/ws/market
GAMMA_API_URL=https://gamma-api.polymarket.com

# 策略覆寫（可選）
SPREAD_OFFSET=0.03
MIN_ORDER_SIZE=100
LOG_LEVEL=INFO
```

---

## 資金配置

### 當前錢包狀態

```
錢包地址: 0x56148f3382acDA14943D1cC27f49cBB9d586d2Ec
網路:     Polygon (Chain ID: 137)
USDC:     $199.91 (Native USDC)
POL:      已充值（用於 gas 費）
```

### 資金計算公式

```
所需資金 = 市場數 × 每單金額 × 每側訂單數 × 2(買賣兩側) × 安全緩衝

當前配置（$200 版本）：
  = 2 × $40 × 1 × 2 × 1.3
  = $208

標準配置（$1000+ 版本）：
  = 5 × $50 × 2 × 2 × 1.5
  = $1,500
```

---

## 運行流程

### 啟動序列

```
1. python main.py
   │
2. 載入 .env 環境變數
   │
3. 載入 config.yaml 策略參數
   │
4. 初始化日誌系統
   │  └→ 控制台輸出 (INFO+)
   │  └→ 檔案輸出 (DEBUG+) → logs/polymaker_YYYYMMDD.log
   │
5. 初始化做市商元件
   │  ├→ MarketDataManager.connect()
   │  │     ├→ aiohttp.ClientSession（HTTP）
   │  │     └→ websockets.connect（WebSocket）
   │  ├→ OrderManager.initialize()
   │  │     └→ ClobClient（CLOB API）
   │  ├→ InventoryManager.initialize()
   │  │     └→ Web3 合約查詢
   │  └→ RiskManager
   │
6. 啟動 4 個並發循環
   │  ├→ 市場選擇    (每 10 分鐘)
   │  ├→ 訂單管理    (每 90 秒)
   │  ├→ 庫存管理    (每 10 分鐘)
   │  └→ 系統監控    (每 5 分鐘)
   │
7. 監聽 Ctrl+C 信號
   │
8. 優雅關閉
      ├→ 取消所有活躍訂單
      ├→ 斷開 WebSocket
      └→ 關閉 HTTP 會話
```

### 命令速查

```bash
# 虛擬環境
cd c:\Users\linus\Desktop\poly-maker
venv\Scripts\activate                         # 啟動虛擬環境
deactivate                                    # 退出虛擬環境

# 系統操作
python demo.py                                # 演示模式（安全）
python main.py                                # 真實運行（會發送訂單）
Ctrl+C                                        # 安全停止

# 工具腳本
python scripts/check_balance_fixed.py         # 檢查錢包餘額
python scripts/estimate_capital.py            # 估算資金需求
python scripts/check_rewards.py               # 查詢獎勵收益

# 資金估算（自定義參數）
python scripts/estimate_capital.py --markets 2 --order-size 40 --buffer 1.3
```

---

## 風險控制機制

| 檢查項 | 閾值 | 動作 |
|--------|------|------|
| 訂單價格範圍 | [0.01, 0.99] | 拒絕超範圍訂單 |
| 單筆最小規模 | 10 股 | 拒絕過小訂單 |
| 單市場訂單上限 | 10 個 | 限制訂單數量 |
| 市場點差過小 | < 1.5% | 觸發緊急撤單 |
| 單市場最大持倉 | $100 | 停止該市場新訂單 |
| 庫存失衡度 | > 30% | 觸發自動再平衡 |

---

## 預期收益

| 資金量 | 市場數 | 點差 | 月收益（保守） | 年化 |
|--------|--------|------|----------------|------|
| $200   | 2      | 4.0% | $1-3           | 8-15% |
| $500   | 3-4    | 3.5% | $5-10          | 10-20% |
| $1,000 | 5      | 3.0% | $10-20         | 12-20% |
| $2,000 | 6-8    | 2.8% | $20-40         | 15-25% |

---

## 已安裝依賴列表（56 個套件）

```
aiohappyeyeballs    2.6.1       aiohttp        3.13.3
aiosignal           1.4.0       annotated-types 0.7.0
anyio               4.12.1      attrs          25.4.0
bitarray            3.8.0       certifi        2026.1.4
charset-normalizer  3.4.4       ckzg           2.1.5
colorama            0.4.6       colorlog       6.10.1
cytoolz             1.1.0       eth-abi        6.0.0b1
eth-account         0.13.7      eth-hash       0.7.1
eth-keyfile         0.8.1       eth-keys       0.7.0
eth-rlp             2.2.0       eth-typing     5.2.1
eth-utils           5.3.1       frozenlist     1.8.0
h11                 0.16.0      h2             4.3.0
hexbytes            1.3.1       hpack          4.1.0
httpcore            1.0.9       httpx          0.28.1
hyperframe          6.1.0       idna           3.11
iniconfig           2.3.0       markdown-it-py 4.0.0
mdurl               0.1.2       multidict      6.7.1
numpy               2.4.1       packaging      26.0
pandas              3.0.0       parsimonious   0.10.0
pluggy              1.6.0       poly-eip712    0.0.1
propcache           0.4.1       py-builder-sdk 0.0.2
py-clob-client      0.34.5      py-order-utils 0.3.2
pycryptodome        3.23.0      pydantic       2.12.5
pydantic-core       2.41.5      pygments       2.19.2
pytest              9.0.2       python-dateutil 2.9.0
python-dotenv       1.2.1       pyunormalize   17.0.0
pywin32             311         pyyaml         6.0.3
regex               2026.1.15   requests       2.32.5
rich                14.3.1      rlp            4.1.0
six                 1.17.0      toolz          1.1.0
types-requests      2.32.4      typing-extensions 4.15.0
typing-inspection   0.4.2       tzdata         2025.3
urllib3             2.6.3       web3           7.14.0
websockets          15.0.1      yarl           1.22.0
```

---

## 開發狀態

| 模組 | 完成度 | 說明 |
|------|--------|------|
| 核心框架 | 100% | 完整的異步架構和生命週期管理 |
| 配置系統 | 100% | .env + YAML 雙層配置 |
| 日誌系統 | 100% | 控制台 + 檔案輪轉 |
| 市場數據 | 90% | HTTP + WebSocket 框架完成，需測試真實數據 |
| 訂單管理 | 80% | 邏輯完成，需集成 py-clob-client API 調用 |
| 庫存管理 | 80% | 邏輯完成，需集成 CTF Exchange 合約調用 |
| 風險控制 | 100% | 價格/規模/持倉/緊急撤單完整 |
| 演示模式 | 100% | 完整模擬，可獨立運行 |
| 工具腳本 | 100% | 餘額檢查/資金估算/獎勵查詢 |
| 文件 | 100% | 12 份詳細文件 |

---

*最後更新：2026-02-12*
*Python 3.12 | Web3.py 7.14.0 | Polygon L2 | Polymarket CLOB*
