"""
SMA Crossover Strategy (이동평균선 교차 전략)
"""
from datetime import datetime
from typing import List, Dict, Any
from collections import deque
from .base import BaseStrategy
from ..models.market_data import Bar
from ..models.trade import Order, OrderSide


class SMACrossoverStrategy(BaseStrategy):
    """
    단순 이동평균선 교차 전략

    단기 이동평균선이 장기 이동평균선을 상향 돌파하면 매수
    단기 이동평균선이 장기 이동평균선을 하향 돌파하면 매도
    """

    def __init__(self, parameters: Dict[str, Any]):
        """
        Initialize SMA Crossover strategy

        Required parameters:
            - symbol: 종목 심볼
            - short_window: 단기 이동평균 기간 (예: 20일)
            - long_window: 장기 이동평균 기간 (예: 50일)
        """
        super().__init__(parameters)
        self.symbol = parameters['symbol']
        self.short_window = parameters.get('short_window', 20)
        self.long_window = parameters.get('long_window', 50)

        # 가격 데이터 저장용 deque
        self.prices = deque(maxlen=self.long_window)

        # 이전 시그널 저장
        self.position = False  # True면 보유 중
        self.prev_short_sma = None
        self.prev_long_sma = None

        self.validate_parameters()

    def validate_parameters(self) -> bool:
        """파라미터 검증"""
        if self.short_window <= 0 or self.long_window <= 0:
            raise ValueError("이동평균 기간은 양수여야 합니다")

        if self.short_window >= self.long_window:
            raise ValueError("단기 이동평균 기간이 장기 이동평균 기간보다 짧아야 합니다")

        return True

    def calculate_sma(self, window: int) -> float:
        """이동평균 계산"""
        if len(self.prices) < window:
            return None

        recent_prices = list(self.prices)[-window:]
        return sum(recent_prices) / window

    def on_data(self, timestamp: datetime, bars: Dict[str, Bar]) -> List[Order]:
        """
        새로운 데이터에 대한 시그널 생성

        Args:
            timestamp: 현재 타임스탬프
            bars: 현재 시장 데이터

        Returns:
            주문 리스트
        """
        orders = []

        # 해당 심볼 데이터 확인
        if self.symbol not in bars:
            return orders

        current_bar = bars[self.symbol]
        price = current_bar.close

        # 가격 데이터 추가
        self.prices.append(price)

        # 충분한 데이터가 쌓일 때까지 대기
        if len(self.prices) < self.long_window:
            return orders

        # 이동평균 계산
        short_sma = self.calculate_sma(self.short_window)
        long_sma = self.calculate_sma(self.long_window)

        if short_sma is None or long_sma is None:
            return orders

        # 크로스오버 감지
        if self.prev_short_sma is not None and self.prev_long_sma is not None:
            # 골든 크로스 (단기 > 장기): 매수 시그널
            if (self.prev_short_sma <= self.prev_long_sma and
                short_sma > long_sma and
                not self.position):

                # 전액 매수 (사용 가능한 자금의 95% 사용)
                order = Order(
                    symbol=self.symbol,
                    side=OrderSide.BUY,
                    quantity=1,  # 포트폴리오에서 계산됨
                    timestamp=timestamp,
                    price=price
                )
                orders.append(order)
                self.position = True

            # 데드 크로스 (단기 < 장기): 매도 시그널
            elif (self.prev_short_sma >= self.prev_long_sma and
                  short_sma < long_sma and
                  self.position):

                # 전량 매도
                order = Order(
                    symbol=self.symbol,
                    side=OrderSide.SELL,
                    quantity=999999,  # 전량 매도 (포트폴리오에서 실제 수량 확인)
                    timestamp=timestamp,
                    price=price
                )
                orders.append(order)
                self.position = False

        # 이전 SMA 값 저장
        self.prev_short_sma = short_sma
        self.prev_long_sma = long_sma

        return orders

    def get_description(self) -> str:
        """전략 설명"""
        return f"SMA 크로스오버: {self.short_window}/{self.long_window}일 - {self.symbol}"
