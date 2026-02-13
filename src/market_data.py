"""市场数据管理模块"""

import asyncio
import logging
import json
from typing import Dict, List, Optional, Any
import aiohttp
import websockets


class MarketDataManager:
    """市场数据管理器"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("PolyMaker.MarketData")

        # API配置
        self.gamma_api_url = config['env']['gamma_api_url']
        self.ws_url = config['env']['ws_url']

        # WebSocket连接
        self.ws_connection = None
        self.subscribed_markets: set = set()

        # 市场数据缓存
        self.market_cache: Dict[str, Dict] = {}
        self.orderbook_cache: Dict[str, Dict] = {}

        # HTTP会话
        self.session: Optional[aiohttp.ClientSession] = None

    async def connect(self):
        """连接到数据源"""
        self.logger.info("连接到Polymarket数据源...")

        # 创建HTTP会话
        self.session = aiohttp.ClientSession()

        # 连接WebSocket
        try:
            self.ws_connection = await websockets.connect(self.ws_url)
            asyncio.create_task(self._ws_listener())
            self.logger.info("WebSocket连接成功")
        except Exception as e:
            self.logger.error(f"WebSocket连接失败: {e}")

    async def disconnect(self):
        """断开连接"""
        if self.ws_connection:
            await self.ws_connection.close()
        if self.session:
            await self.session.close()

    async def get_active_markets(self) -> List[Dict]:
        """获取活跃市场列表"""
        try:
            url = f"{self.gamma_api_url}/markets"
            params = {
                'active': 'true',
                'closed': 'false',
                'limit': 100
            }

            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    markets = data.get('data', [])

                    # 过滤市场
                    filtered_markets = self._filter_markets(markets)

                    self.logger.info(f"获取到 {len(filtered_markets)} 个符合条件的市场")
                    return filtered_markets
                else:
                    self.logger.error(f"获取市场失败: {response.status}")
                    return []

        except Exception as e:
            self.logger.error(f"获取活跃市场错误: {e}")
            return []

    def _filter_markets(self, markets: List[Dict]) -> List[Dict]:
        """过滤市场"""
        filter_config = self.config['strategy']['market_filter']
        min_volume = self.config['strategy']['min_volume_24h']

        filtered = []
        for market in markets:
            # 检查交易量
            if market.get('volume', 0) < min_volume:
                continue

            # 检查结束时间
            # end_date = market.get('end_date_iso')
            # if end_date:
            #     # 至少24小时未结束
            #     pass

            # 添加额外字段用于评分
            market['volume_24h'] = market.get('volume', 0)
            market['liquidity'] = market.get('liquidity', 0)
            market['spread'] = self._estimate_spread(market)

            filtered.append(market)

        return filtered

    def _estimate_spread(self, market: Dict) -> float:
        """估算点差"""
        # 从订单簿或价格数据估算点差
        # 简化实现：返回默认值
        return 0.05

    async def subscribe_market(self, market_id: str):
        """订阅市场数据"""
        if market_id in self.subscribed_markets:
            return

        if not self.ws_connection:
            self.logger.warning("WebSocket未连接，无法订阅市场")
            return

        try:
            subscribe_msg = {
                'type': 'subscribe',
                'market': market_id
            }
            await self.ws_connection.send(json.dumps(subscribe_msg))
            self.subscribed_markets.add(market_id)
            self.logger.debug(f"已订阅市场: {market_id}")

        except Exception as e:
            self.logger.error(f"订阅市场 {market_id} 失败: {e}")

    async def _ws_listener(self):
        """WebSocket消息监听器"""
        try:
            async for message in self.ws_connection:
                data = json.loads(message)
                await self._handle_ws_message(data)
        except Exception as e:
            self.logger.error(f"WebSocket监听错误: {e}")

    async def _handle_ws_message(self, data: Dict):
        """处理WebSocket消息"""
        msg_type = data.get('type')
        market_id = data.get('market')

        if msg_type == 'book':
            # 订单簿更新
            self.orderbook_cache[market_id] = data

        elif msg_type == 'price_change':
            # 价格变化
            if market_id not in self.market_cache:
                self.market_cache[market_id] = {}
            self.market_cache[market_id]['last_price'] = data.get('price')

    async def get_market_data(self, market_id: str) -> Optional[Dict]:
        """获取市场数据"""
        # 从缓存获取订单簿
        orderbook = self.orderbook_cache.get(market_id)
        if not orderbook:
            return None

        # 计算中点
        best_bid = orderbook.get('bids', [[0]])[0][0] if orderbook.get('bids') else 0
        best_ask = orderbook.get('asks', [[1]])[0][0] if orderbook.get('asks') else 1
        midpoint = (best_bid + best_ask) / 2

        return {
            'market_id': market_id,
            'midpoint': midpoint,
            'best_bid': best_bid,
            'best_ask': best_ask,
            'spread': best_ask - best_bid,
            'orderbook': orderbook
        }
