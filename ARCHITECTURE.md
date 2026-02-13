# 系统架构说明

## 项目结构

```
poly-maker/
├── main.py                     # 入口文件
├── config.yaml                 # 策略配置
├── .env                        # 环境变量（私钥等）
├── requirements.txt            # Python依赖
│
├── src/                        # 核心代码
│   ├── __init__.py
│   ├── config.py              # 配置加载
│   ├── logger.py              # 日志系统
│   ├── market_maker.py        # 做市商主逻辑
│   ├── market_data.py         # 市场数据获取
│   ├── order_manager.py       # 订单管理
│   ├── inventory_manager.py   # 库存管理
│   └── risk_manager.py        # 风险控制
│
├── scripts/                    # 工具脚本
│   ├── check_rewards.py       # 查询奖励
│   └── estimate_capital.py    # 资金估算
│
├── logs/                       # 日志文件（自动生成）
│
└── docs/                       # 文档
    ├── README.md              # 项目介绍
    ├── SETUP.md               # 设置指南
    ├── STRATEGY.md            # 策略详解
    └── ARCHITECTURE.md        # 本文件
```

## 系统组件

### 1. MarketMaker (核心协调器)

```
market_maker.py
├── 市场选择循环
│   ├── 获取活跃市场
│   ├── 评分排序
│   └── 选择目标市场
│
├── 订单管理循环
│   ├── 获取市场数据
│   ├── 计算目标订单
│   ├── 风险检查
│   └── 更新订单
│
├── 库存管理循环
│   ├── 检查失衡
│   ├── 触发再平衡
│   └── 自动合并
│
└── 监控循环
    └── 输出状态
```

### 2. MarketDataManager (数据层)

```
market_data.py
│
├── HTTP API
│   ├── Gamma API (市场元数据)
│   └── REST API (历史数据)
│
├── WebSocket
│   ├── 订单簿更新
│   ├── 价格变化
│   └── 成交信息
│
└── 数据缓存
    ├── 市场列表
    └── 订单簿快照
```

### 3. OrderManager (订单层)

```
order_manager.py
│
├── CLOB Client
│   ├── 创建订单 (POST)
│   ├── 取消订单 (DELETE)
│   └── 查询订单 (GET)
│
└── 订单追踪
    ├── 活跃订单映射
    └── 订单状态更新
```

### 4. InventoryManager (库存层)

```
inventory_manager.py
│
├── 持仓查询
│   ├── YES代币余额
│   ├── NO代币余额
│   └── USDC余额
│
├── 再平衡逻辑
│   ├── 计算失衡度
│   ├── 决策再平衡方式
│   └── 执行合并/对冲
│
└── CTF Exchange交互
    ├── Split (USDC → YES+NO)
    ├── Merge (YES+NO → USDC)
    └── Redeem (赎回获胜代币)
```

### 5. RiskManager (风险层)

```
risk_manager.py
│
├── 订单检查
│   ├── 价格合理性
│   ├── 规模限制
│   └── 数量限制
│
├── 持仓检查
│   ├── 单市场持仓上限
│   └── 总持仓限制
│
└── 紧急逻辑
    ├── 点差预警
    └── 触发撤单
```

## 数据流

### 启动流程

```
1. main.py
   ↓
2. 加载配置 (config.py)
   ↓
3. 初始化做市商
   ├── 连接MarketDataManager
   ├── 初始化OrderManager
   └── 初始化InventoryManager
   ↓
4. 启动主循环
   ├── 市场选择循环
   ├── 订单管理循环
   ├── 库存管理循环
   └── 监控循环
```

### 订单更新流程

```
1. 市场数据更新 (WebSocket)
   ↓
2. 计算中点价格
   ↓
3. 计算目标订单
   ├── 买单: midpoint - spread_offset
   └── 卖单: midpoint + spread_offset
   ↓
4. 风险检查
   ├── 价格合理性 ✓
   ├── 规模限制 ✓
   └── 持仓限制 ✓
   ↓
5. 取消旧订单
   ↓
6. 创建新订单
   ↓
7. 更新订单追踪
```

### 库存再平衡流程

```
1. 定期检查 (每5分钟)
   ↓
2. 计算失衡度
   imbalance = (YES - NO) / (YES + NO)
   ↓
3. 判断阈值
   |imbalance| > threshold?
   ↓
4. 选择再平衡方式
   ├── 优先: 合并YES+NO
   ├── 次优: 调整订单比例
   └── 最后: 市价对冲
   ↓
5. 执行再平衡
   ↓
6. 更新库存缓存
```

## API集成

### Polymarket CLOB API

```python
# 订单相关
POST /orders          # 创建订单
DELETE /orders/:id    # 取消订单
GET /orders           # 查询订单

# 市场数据
GET /markets          # 市场列表
GET /orderbook/:id    # 订单簿

# 账户
GET /balances         # 余额查询
```

### Gamma API

```python
# 市场元数据
GET /markets          # 活跃市场
GET /events           # 事件信息
```

### WebSocket

```python
# 订阅
{
  "type": "subscribe",
  "market": "market_id"
}

# 消息类型
- book: 订单簿更新
- price_change: 价格变化
- trade: 成交信息
```

## 配置优先级

```
1. 命令行参数（最高优先级）
   ↓
2. 环境变量 (.env)
   ↓
3. 配置文件 (config.yaml)
   ↓
4. 默认值（最低优先级）
```

## 日志系统

### 日志级别

- **DEBUG**: 详细的调试信息
- **INFO**: 常规操作信息
- **WARNING**: 警告（如接近风险限制）
- **ERROR**: 错误（需要人工介入）

### 日志输出

```
控制台输出: INFO及以上
文件输出: DEBUG及以上

文件位置: logs/polymaker_YYYYMMDD.log
轮转策略: 10MB per file, 保留5个备份
```

## 错误处理

### 网络错误

```python
try:
    await api_call()
except aiohttp.ClientError:
    # 重试逻辑
    await asyncio.sleep(5)
    retry()
```

### API错误

```python
if response.status != 200:
    logger.error(f"API错误: {response.status}")
    # 记录但不崩溃
    continue
```

### 致命错误

```python
try:
    await critical_operation()
except CriticalError:
    # 取消所有订单
    await order_manager.cancel_all()
    # 优雅退出
    sys.exit(1)
```

## 性能优化

### 并发处理

```python
# 并行订阅多个市场
tasks = [
    subscribe_market(market_id)
    for market_id in active_markets
]
await asyncio.gather(*tasks)
```

### 数据缓存

- 市场列表: 10分钟缓存
- 订单簿: 实时更新（WebSocket）
- 库存数据: 5分钟缓存

### 批量操作

```python
# 批量创建订单
await clob_client.post_orders([
    order1, order2, order3
])
```

## 安全考虑

### 私钥管理

```python
# 永远不要硬编码私钥
private_key = os.getenv('PRIVATE_KEY')

# 使用环境变量
# 考虑使用硬件钱包
```

### 交易签名

```python
# 所有交易本地签名
signed_tx = account.sign_transaction(tx)

# 只发送签名后的交易
await web3.eth.send_raw_transaction(signed_tx)
```

### 权限最小化

```python
# 只授权必要的合约
await approve_token(ctf_exchange, amount)

# 不要授权无限额度
# 定期检查授权状态
```

## 扩展性

### 添加新策略

1. 继承 `MarketMaker` 基类
2. 重写 `_calculate_target_orders()` 方法
3. 在 `config.yaml` 中配置策略类型

### 添加新数据源

1. 继承 `MarketDataManager`
2. 实现数据获取接口
3. 注册到配置系统

### 添加新风险规则

1. 在 `RiskManager` 中添加检查方法
2. 在订单流程中调用检查
3. 配置触发阈值

## 监控与告警

### 健康检查

```python
# 每分钟检查
- WebSocket连接状态
- 订单数量
- 库存失衡度
- API响应时间
```

### 告警条件

- 订单意外成交
- 库存失衡超过阈值
- WebSocket断线
- API连续失败

### 未来扩展

- Telegram/Discord通知
- Prometheus指标导出
- Grafana仪表板
