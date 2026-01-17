"""
RSI Strategy (상대강도지수 전략)
"""
from datetime import datetime
from typing import List, Dict, Any
from collections import deque
from .base import BaseStrategy
from ..models.market_data import Bar
from ..models.trade import Order, OrderSide


class RSIStrategy(BaseStrategy):
    """
    RSI (Relative Strength Index) 전략

    RSI가 과매도 구간(예: 30 이하)에 진입하면 매수
    RSI가 과매수 구간(예: 70 이상)에 진입하면 매도
    """

    def __init__(self, parameters: Dict[str, Any]):
        """
        Initialize RSI strategy

        Required parameters:
            - symbol: 종목 심볼
            - period: RSI 계산 기간 (기본: 14일)
            - oversold: 과매도 기준 (기본: 30)
            - overbought: 과매수 기준 (기본: 70)
        """
        super().__init__(parameters)
        self.symbol = parameters['symbol']
        self.period = parameters.get('period', 14)
        self.oversold = parameters.get('oversold', 30)
        self.overbought = parameters.get('overbought', 70)

        # 가격 변화 저장용
        self.prices = deque(maxlen=self.period + 1)
        self.gains = deque(maxlen=self.period)
        self.losses = deque(maxlen=self.period)

        # 포지션 상태
        self.position = False

        self.validate_parameters()

    def validate_parameters(self) -> bool:
        """파라미터 검증"""
        if self.period <= 0:
            raise ValueError("RSI 기간은 양수여야 합니다")

        if not (0 <= self.oversold < self.overbought <= 100):
            raise ValueError("과매도 < 과매수 기준이어야 하며, 0-100 범위 내여야 합니다")

        return True

    def calculate_rsi(self) -> float:
        """RSI 계산"""
        if len(self.gains) < self.period:
            return None

        avg_gain = sum(self.gains) / self.period
        avg_loss = sum(self.losses) / self.period

        if avg_loss == 0:
            return 100

        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))

        return rsi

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

        # 최소 2개의 가격이 필요 (변화량 계산)
        if len(self.prices) < 2:
            return orders

        # 가격 변화 계산
        change = self.prices[-1] - self.prices[-2]

        if change > 0:
            self.gains.append(change)
            self.losses.append(0)
        else:
            self.gains.append(0)
            self.losses.append(abs(change))

        # RSI 계산
        rsi = self.calculate_rsi()

        if rsi is None:
            return orders

        # RSI 기반 매매 시그널
        # 과매도 구간에서 매수
        if rsi <= self.oversold and not self.position:
            order = Order(
                symbol=self.symbol,
                side=OrderSide.BUY,
                quantity=1,  # 포트폴리오에서 계산됨
                timestamp=timestamp,
                price=price
            )
            orders.append(order)
            self.position = True

        # 과매수 구간에서 매도
        elif rsi >= self.overbought and self.position:
            order = Order(
                symbol=self.symbol,
                side=OrderSide.SELL,
                quantity=999999,  # 전량 매도
                timestamp=timestamp,
                price=price
            )
            orders.append(order)
            self.position = False

        return orders

    def get_description(self) -> str:
        """전략 설명"""
        return f"RSI({self.period}): {self.oversold}/{self.overbought} - {self.symbol}"
