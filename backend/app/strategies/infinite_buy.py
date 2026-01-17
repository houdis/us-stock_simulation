"""
무한매수법 Ver 2.1 (영혼법) - Raon's Infinite Buy Strategy
"""
from datetime import datetime
from typing import List, Dict, Any
from .base import BaseStrategy
from ..models.market_data import Bar
from ..models.trade import Order, OrderSide


class InfiniteBuyStrategy(BaseStrategy):
    """
    무한매수법 Ver 2.1 (영혼법)

    3배 레버리지 ETF의 변동성을 활용한 퀀트 투자법
    - 원금을 40회로 분할하여 매일 매수
    - 평단가 대비 10% 상승 시 전량 익절
    - 40회차 소진 시 영혼법 모드로 전환
    """

    def __init__(self, parameters: Dict[str, Any]):
        """
        Initialize Infinite Buy strategy

        Required parameters:
            - symbol: 종목 (TQQQ, SOXL, BULZ 등)
            - total_budget: 총 투자 원금 (기본: 초기 자본의 90%)
            - n_splits: 분할 횟수 (기본: 40)
            - target_profit: 익절 수익률 (기본: 0.10 = 10%)
        """
        super().__init__(parameters)
        self.symbol = parameters['symbol']
        self.total_budget = parameters.get('total_budget', None)
        self.n_splits = parameters.get('n_splits', 40)
        self.target_profit = parameters.get('target_profit', 0.10)

        # 상태 변수
        self.current_day = 0  # 현재 매수 시도 회차
        self.total_shares = 0.0  # 총 보유 주식 수
        self.total_cost = 0.0  # 총 매수 비용
        self.avg_price = 0.0  # 평단가

        # 영혼법 모드
        self.is_soul_mode = False
        self.soul_shares = 0.0  # 영혼 주식 수
        self.soul_cost = 0.0  # 영혼 비용
        self.soul_avg_price = 0.0  # 영혼 평단가
        self.soul_day = 0  # 영혼 회차

        # 본체 (40회차 소진 시 물려있는 주식)
        self.body_shares = 0.0
        self.body_cost = 0.0
        self.body_avg_price = 0.0

        self.validate_parameters()

    def validate_parameters(self) -> bool:
        """파라미터 검증"""
        if self.n_splits <= 0:
            raise ValueError("분할 횟수는 양수여야 합니다")

        if self.target_profit <= 0:
            raise ValueError("익절 수익률은 양수여야 합니다")

        return True

    def get_daily_limit(self, initial_capital: float = None) -> float:
        """1일 매수 시도액 계산"""
        if self.total_budget is None and initial_capital:
            # 초기 자본의 90%를 사용 (10%는 여유금)
            self.total_budget = initial_capital * 0.9

        return self.total_budget / self.n_splits

    def update_avg_price(self):
        """평단가 업데이트"""
        if self.total_shares > 0:
            self.avg_price = self.total_cost / self.total_shares

        if self.soul_shares > 0:
            self.soul_avg_price = self.soul_cost / self.soul_shares

        if self.body_shares > 0:
            self.body_avg_price = self.body_cost / self.body_shares

    def should_buy(self, current_price: float) -> bool:
        """매수 가능 여부 확인"""
        # 정상 모드: 40회차 미만
        if not self.is_soul_mode and self.current_day < self.n_splits:
            return True

        # 영혼 모드: 영혼 회차가 40회차 미만
        if self.is_soul_mode and self.soul_day < self.n_splits:
            return True

        return False

    def should_sell(self, current_price: float) -> tuple[bool, float, str]:
        """
        매도 가능 여부 확인

        Returns:
            (매도 여부, 매도 수량, 모드)
        """
        # 정상 모드: 평단가 대비 10% 익절
        if not self.is_soul_mode and self.total_shares > 0:
            if current_price >= self.avg_price * (1 + self.target_profit):
                return (True, self.total_shares, "normal")

        # 영혼 모드: 영혼 + 본체 합산 수익 확인
        if self.is_soul_mode:
            # 영혼 수익
            soul_profit = 0
            if self.soul_shares > 0:
                soul_profit = (current_price - self.soul_avg_price) * self.soul_shares

            # 본체 평가손익
            body_pnl = 0
            if self.body_shares > 0:
                body_pnl = (current_price - self.body_avg_price) * self.body_shares

            # 합산 수익이 0 이상이면 전량 매도
            if soul_profit + body_pnl >= 0:
                total_shares = self.soul_shares + self.body_shares
                return (True, total_shares, "soul")

        return (False, 0, "")

    def on_data(self, timestamp: datetime, bars: Dict[str, Bar]) -> List[Order]:
        """
        매일 매매 로직 실행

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
        current_price = current_bar.close

        # 초기 자본 추정 (첫 거래일에만)
        if self.total_budget is None and self.current_day == 0:
            # 백테스트 엔진에서 전달될 초기 자본을 추정
            # 임시로 큰 값 설정 (엔진에서 실제 자본으로 계산됨)
            self.total_budget = 10000 * 0.9

        daily_limit = self.get_daily_limit(10000)  # 기본값

        # === 매도 체크 (익절) ===
        should_sell_flag, sell_quantity, sell_mode = self.should_sell(current_price)

        if should_sell_flag and sell_quantity > 0:
            # 익절 매도
            sell_order = Order(
                symbol=self.symbol,
                side=OrderSide.SELL,
                quantity=sell_quantity,
                timestamp=timestamp,
                price=current_price
            )
            orders.append(sell_order)

            # 상태 초기화
            if sell_mode == "normal":
                # 정상 모드 익절 -> 전체 리셋
                self.total_shares = 0
                self.total_cost = 0
                self.avg_price = 0
                self.current_day = 0
            elif sell_mode == "soul":
                # 영혼 모드 익절 -> 전체 리셋
                self.total_shares = 0
                self.total_cost = 0
                self.avg_price = 0
                self.soul_shares = 0
                self.soul_cost = 0
                self.soul_avg_price = 0
                self.body_shares = 0
                self.body_cost = 0
                self.body_avg_price = 0
                self.is_soul_mode = False
                self.current_day = 0
                self.soul_day = 0

            return orders

        # === 매수 체크 ===
        if not self.should_buy(current_price):
            # 40회차 소진 -> 영혼법 모드 전환
            if not self.is_soul_mode and self.current_day >= self.n_splits:
                # 본체로 이동
                self.body_shares = self.total_shares
                self.body_cost = self.total_cost
                self.body_avg_price = self.avg_price

                # 영혼 시작
                self.is_soul_mode = True
                self.soul_day = 0
                self.total_shares = 0
                self.total_cost = 0
                self.avg_price = 0

            return orders

        # === 매수 주문 생성 ===
        # Order A: 평단가에 50% 매수
        if self.avg_price > 0:
            order_a_amount = daily_limit * 0.5
            order_a_quantity = order_a_amount / self.avg_price

            # 평단가보다 낮거나 같을 때만 체결 (LOC 시뮬레이션)
            if current_price <= self.avg_price:
                order_a = Order(
                    symbol=self.symbol,
                    side=OrderSide.BUY,
                    quantity=order_a_quantity,
                    timestamp=timestamp,
                    price=self.avg_price
                )
                orders.append(order_a)

                # 상태 업데이트
                if self.is_soul_mode:
                    self.soul_shares += order_a_quantity
                    self.soul_cost += order_a_amount
                else:
                    self.total_shares += order_a_quantity
                    self.total_cost += order_a_amount

        # Order B: 현재가 * 1.15에 50% 매수 (무조건 체결)
        order_b_amount = daily_limit * 0.5
        order_b_price = current_price * 1.15
        order_b_quantity = order_b_amount / order_b_price

        order_b = Order(
            symbol=self.symbol,
            side=OrderSide.BUY,
            quantity=order_b_quantity,
            timestamp=timestamp,
            price=current_price  # 종가에 체결로 시뮬레이션
        )
        orders.append(order_b)

        # 상태 업데이트
        actual_cost = order_b_quantity * current_price
        if self.is_soul_mode:
            self.soul_shares += order_b_quantity
            self.soul_cost += actual_cost
            self.soul_day += 1
        else:
            self.total_shares += order_b_quantity
            self.total_cost += actual_cost
            self.current_day += 1

        # 평단가 업데이트
        self.update_avg_price()

        return orders

    def get_description(self) -> str:
        """전략 설명"""
        mode = "영혼법" if self.is_soul_mode else "정상"
        return f"무한매수법 v2.1: {self.symbol} ({self.current_day}/{self.n_splits}회차, {mode})"
