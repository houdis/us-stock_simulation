"""
세븐 스플릿(Seven Split) 투자 전략

계좌 분할을 통해 심리적 약점을 극복하고 기계적으로 수익을 확정하는 시스템 매매 기법
- 7개의 독립된 계좌로 분할 운영
- No.1: 장기 투자 (목표 수익률 10%+)
- No.2-7: 단기 트레이딩 (수익 발생 시 즉시 실현)
- 이전 계좌 대비 -3% 하락 시 다음 계좌에서 매수
- 동일 금액으로 매수 (물타기 금지)
"""
from datetime import datetime
from typing import List, Dict, Any
from .base import BaseStrategy
from ..models.market_data import Bar
from ..models.trade import Order, OrderSide


class SevenSplitStrategy(BaseStrategy):
    """
    세븐 스플릿(Seven Split) 투자 전략

    7개의 계좌로 분할하여 하락 시 분할 매수, 반등 시 수익 실현
    """

    def __init__(self, parameters: Dict[str, Any]):
        """
        Initialize Seven Split strategy

        Required parameters:
            - symbol: 거래할 종목 심볼
            - n_accounts: 분할 계좌 개수 (기본: 7)
            - initial_position_pct: 초기 포지션 비중 (기본: 0.05 = 5%)
            - drop_threshold: 추가 매수 하락 기준 (기본: 0.03 = 3%)
            - account1_target: 1번 계좌 목표 수익률 (기본: 0.10 = 10%)
            - max_position_pct: 전체 최대 포지션 비중 (기본: 0.90 = 90%)
        """
        super().__init__(parameters)
        self.symbol = parameters['symbol']
        self.n_accounts = parameters.get('n_accounts', 7)
        self.initial_position_pct = parameters.get('initial_position_pct', 0.05)
        self.drop_threshold = parameters.get('drop_threshold', 0.03)
        self.account1_target = parameters.get('account1_target', 0.10)
        self.max_position_pct = parameters.get('max_position_pct', 0.90)

        # N개 계좌 상태 관리
        # 각 계좌: {'shares': 보유주식수, 'cost': 총매수금액, 'avg_price': 평단가, 'entry_price': 진입가격}
        self.accounts = [
            {'shares': 0.0, 'cost': 0.0, 'avg_price': 0.0, 'entry_price': 0.0}
            for _ in range(self.n_accounts)
        ]

        # 초기화 플래그
        self.initialized = False

        self.validate_parameters()

    def validate_parameters(self) -> bool:
        """파라미터 검증"""
        if self.n_accounts < 2 or self.n_accounts > 20:
            raise ValueError("계좌 개수는 2~20개 사이여야 합니다")

        if self.initial_position_pct <= 0 or self.initial_position_pct > 1:
            raise ValueError("초기 포지션 비중은 0과 1 사이여야 합니다")

        if self.drop_threshold <= 0:
            raise ValueError("하락 기준은 양수여야 합니다")

        if self.account1_target <= 0:
            raise ValueError("목표 수익률은 양수여야 합니다")

        if self.max_position_pct <= 0 or self.max_position_pct > 1:
            raise ValueError("최대 포지션 비중은 0과 1 사이여야 합니다")

        return True

    def get_account_unit_size(self, initial_capital: float) -> float:
        """계좌별 매수 단위 금액 계산"""
        # 전체 투자금을 N개 계좌로 균등 분할
        total_budget = initial_capital * self.max_position_pct
        return total_budget / self.n_accounts

    def update_account_avg_price(self, account_idx: int):
        """계좌의 평단가 업데이트"""
        account = self.accounts[account_idx]
        if account['shares'] > 0:
            account['avg_price'] = account['cost'] / account['shares']

    def get_next_buy_account(self, current_price: float) -> int:
        """
        다음 매수할 계좌 번호 결정

        Returns:
            매수할 계좌 인덱스 (0~n-1), 매수 불가 시 -1
        """
        # No.1 계좌가 비어있으면 No.1부터 시작
        if self.accounts[0]['shares'] == 0:
            return 0

        # 각 계좌를 순회하며 매수 조건 확인
        for i in range(self.n_accounts):
            account = self.accounts[i]

            # 이미 보유 중인 계좌는 스킵
            if account['shares'] > 0:
                # 다음 계좌에서 매수 가능한지 확인
                if i < self.n_accounts - 1:  # 마지막 계좌가 아니면
                    next_account = self.accounts[i + 1]
                    # 다음 계좌가 비어있고, 현재 계좌가 -3% 이상 하락했으면
                    if next_account['shares'] == 0:
                        drop_ratio = (current_price - account['avg_price']) / account['avg_price']
                        if drop_ratio <= -self.drop_threshold:
                            return i + 1
                continue

        return -1

    def get_sell_accounts(self, current_price: float) -> List[int]:
        """
        매도할 계좌 번호들 결정

        Returns:
            매도할 계좌 인덱스 리스트
        """
        sell_accounts = []

        for i in range(self.n_accounts):
            account = self.accounts[i]

            if account['shares'] <= 0:
                continue

            # No.1 계좌: 목표 수익률 달성 시 매도
            if i == 0:
                profit_ratio = (current_price - account['avg_price']) / account['avg_price']
                if profit_ratio >= self.account1_target:
                    sell_accounts.append(i)

            # No.2~N 계좌: 수익 발생 시 즉시 매도
            else:
                if current_price > account['avg_price']:
                    sell_accounts.append(i)

        return sell_accounts

    def on_data(self, timestamp: datetime, bars: Dict[str, Bar]) -> List[Order]:
        """
        매 시점마다 매매 로직 실행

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
        if not self.initialized:
            # 백테스트 엔진에서 초기 자본을 전달받아야 함
            # 임시로 기본값 설정
            self.unit_size = self.get_account_unit_size(10000)
            self.initialized = True

        # === 매도 체크 ===
        sell_accounts = self.get_sell_accounts(current_price)

        for account_idx in sell_accounts:
            account = self.accounts[account_idx]

            if account['shares'] > 0:
                # 매도 주문 생성
                sell_order = Order(
                    symbol=self.symbol,
                    side=OrderSide.SELL,
                    quantity=account['shares'],
                    timestamp=timestamp,
                    price=current_price
                )
                orders.append(sell_order)

                # 계좌 초기화
                account['shares'] = 0.0
                account['cost'] = 0.0
                account['avg_price'] = 0.0
                account['entry_price'] = 0.0

        # 매도가 있었으면 매수는 하지 않음
        if len(orders) > 0:
            return orders

        # === 매수 체크 ===
        buy_account_idx = self.get_next_buy_account(current_price)

        if buy_account_idx >= 0:
            account = self.accounts[buy_account_idx]

            # 매수 수량 계산
            buy_amount = self.unit_size
            buy_quantity = buy_amount / current_price

            # 매수 주문 생성
            buy_order = Order(
                symbol=self.symbol,
                side=OrderSide.BUY,
                quantity=buy_quantity,
                timestamp=timestamp,
                price=current_price
            )
            orders.append(buy_order)

            # 계좌 상태 업데이트
            account['shares'] += buy_quantity
            account['cost'] += buy_amount
            account['entry_price'] = current_price  # 진입 가격 기록
            self.update_account_avg_price(buy_account_idx)

        return orders

    def get_description(self) -> str:
        """전략 설명"""
        active_accounts = sum(1 for acc in self.accounts if acc['shares'] > 0)
        return f"세븐 스플릿: {self.symbol} (활성 계좌: {active_accounts}/{self.n_accounts})"

    def get_status(self) -> Dict[str, Any]:
        """현재 전략 상태 반환"""
        status = {
            'symbol': self.symbol,
            'accounts': []
        }

        for i, account in enumerate(self.accounts):
            if account['shares'] > 0:
                status['accounts'].append({
                    'account_number': i + 1,
                    'shares': account['shares'],
                    'avg_price': account['avg_price'],
                    'cost': account['cost']
                })

        return status
