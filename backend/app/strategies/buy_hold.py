"""
Buy and Hold Strategy (매수 후 보유 전략)
"""
from datetime import datetime
from typing import List, Dict, Any
from .base import BaseStrategy
from ..models.market_data import Bar
from ..models.trade import Order, OrderSide


class BuyHoldStrategy(BaseStrategy):
    """
    매수 후 보유 전략

    첫 거래일에 전액 매수 후 보유
    """

    def __init__(self, parameters: Dict[str, Any]):
        """
        Initialize Buy and Hold strategy

        Required parameters:
            - symbol: 종목 심볼
        """
        super().__init__(parameters)
        self.symbol = parameters['symbol']
        self.bought = False

        self.validate_parameters()

    def validate_parameters(self) -> bool:
        """파라미터 검증"""
        if not self.symbol:
            raise ValueError("종목 심볼이 필요합니다")

        return True

    def on_data(self, timestamp: datetime, bars: Dict[str, Bar]) -> List[Order]:
        """
        새로운 데이터에 대한 시그널 생성

        Args:
            timestamp: 현재 타임스탬프
            bars: 현재 시장 데이터

        Returns:
            주문 리스트 (첫 거래일에만 매수 주문)
        """
        orders = []

        # 해당 심볼 데이터 확인
        if self.symbol not in bars:
            return orders

        # 아직 매수하지 않았다면 매수
        if not self.bought:
            current_bar = bars[self.symbol]
            price = current_bar.close

            # 전액 매수 주문
            order = Order(
                symbol=self.symbol,
                side=OrderSide.BUY,
                quantity=1,  # 포트폴리오에서 전액으로 계산됨
                timestamp=timestamp,
                price=price
            )
            orders.append(order)
            self.bought = True

        # 이후로는 아무 것도 하지 않음 (보유)
        return orders

    def get_description(self) -> str:
        """전략 설명"""
        return f"매수 후 보유: {self.symbol}"
