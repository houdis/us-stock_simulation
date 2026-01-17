"""
Strategy registry for managing available strategies
"""
from typing import Dict, Type, Any
from .base import BaseStrategy
from .dca import DCAStrategy
from .sma_crossover import SMACrossoverStrategy
from .rsi import RSIStrategy
from .buy_hold import BuyHoldStrategy
from .infinite_buy import InfiniteBuyStrategy
from .seven_split import SevenSplitStrategy


class StrategyRegistry:
    """Registry for all available strategies"""

    _strategies: Dict[str, Type[BaseStrategy]] = {}

    @classmethod
    def register(cls, name: str, strategy_class: Type[BaseStrategy]):
        """Register a strategy"""
        cls._strategies[name] = strategy_class

    @classmethod
    def get_strategy(cls, name: str, parameters: Dict[str, Any]) -> BaseStrategy:
        """
        Get strategy instance by name

        Args:
            name: Strategy name
            parameters: Strategy parameters

        Returns:
            Strategy instance

        Raises:
            ValueError if strategy not found
        """
        if name not in cls._strategies:
            raise ValueError(f"전략 '{name}'을(를) 찾을 수 없습니다. 사용 가능한 전략: {list(cls._strategies.keys())}")

        strategy_class = cls._strategies[name]
        return strategy_class(parameters)

    @classmethod
    def list_strategies(cls) -> Dict[str, Dict[str, str]]:
        """
        Get list of available strategies with detailed info

        Returns:
            Dict mapping strategy names to info (korean_name, description, detailed_description)
        """
        strategy_info = {
            'dca': {
                'korean_name': 'DCA (적립식 투자)',
                'description': '정기적으로 일정 금액을 투자하는 전략',
                'detailed_description': '''
**DCA (Dollar Cost Averaging) 전략**

정기적으로 일정 금액을 투자하여 평균 매수가를 낮추는 전략입니다.

**특징:**
- 시장 타이밍을 고민할 필요 없음
- 변동성에 강함
- 장기 투자에 적합

**파라미터:**
- 투자 금액: 매 주기마다 투자할 금액
- 투자 주기: 매일/매주/매월
'''
            },
            'sma_crossover': {
                'korean_name': 'SMA 크로스오버',
                'description': '이동평균선 교차 전략',
                'detailed_description': '''
**SMA 크로스오버 전략**

단기 이동평균선이 장기 이동평균선을 상향/하향 돌파할 때 매수/매도하는 기술적 분석 전략입니다.

**특징:**
- 추세 추종 전략
- 골든 크로스/데드 크로스 활용
- 중장기 트렌드 포착

**파라미터:**
- 단기 이동평균: 짧은 기간 (예: 20일)
- 장기 이동평균: 긴 기간 (예: 50일)
'''
            },
            'rsi': {
                'korean_name': 'RSI (상대강도지수)',
                'description': '과매수/과매도 구간 기반 전략',
                'detailed_description': '''
**RSI (Relative Strength Index) 전략**

상대강도지수를 이용해 과매수/과매도 구간을 판단하여 역추세 매매를 하는 전략입니다.

**특징:**
- 모멘텀 지표 활용
- 과매도 구간에서 매수, 과매수 구간에서 매도
- 횡보장에 유리

**파라미터:**
- RSI 기간: 계산 기간 (기본 14일)
- 과매도 기준: 매수 신호 (기본 30)
- 과매수 기준: 매도 신호 (기본 70)
'''
            },
            'buy_hold': {
                'korean_name': '매수 후 보유 (Buy & Hold)',
                'description': '첫 거래일에 매수 후 계속 보유',
                'detailed_description': '''
**매수 후 보유 전략**

시작일에 전체 자본으로 매수한 후 종료일까지 계속 보유하는 가장 단순한 전략입니다.

**특징:**
- 가장 단순한 전략
- 거래 비용 최소화
- 장기 상승장에 최적화
- 다른 전략과 벤치마크 비교용

**파라미터:**
- 종목 심볼만 필요
'''
            },
            'infinite_buy': {
                'korean_name': '무한매수법 v2.1 (영혼법)',
                'description': '3배 레버리지 ETF 변동성 활용',
                'detailed_description': '''
**무한매수법 Ver 2.1 (영혼법)**

라온의 3배 레버리지 ETF 변동성을 활용한 퀀트 투자법입니다.

**특징:**
- 원금을 40회로 분할하여 매일 매수
- 평단가 대비 10% 상승 시 전량 익절
- 40회차 소진 시 영혼법 모드로 전환
- Order A: 평단가에 50% 매수 (LOC)
- Order B: 현재가 * 1.15에 50% 매수

**파라미터:**
- 분할 횟수: 40회 (권장)
- 익절 수익률: 10% (권장)

**적합한 자산:**
- TQQQ, SOXL, BULZ 등 3배 레버리지 ETF
'''
            },
            'seven_split': {
                'korean_name': '세븐 스플릿 (계좌 분할 매매)',
                'description': '계좌 분할로 심리적 약점 극복',
                'detailed_description': '''
**세븐 스플릿 전략**

박성현 작가의 계좌 분할 투자법으로, 7개(또는 N개) 계좌로 분할하여 하락 시 분할 매수, 반등 시 수익을 확정하는 전략입니다.

**특징:**
- No.1 계좌: 장기 투자 (목표 수익률 10%+)
- No.2~N 계좌: 단기 트레이딩 (수익 발생 즉시 매도)
- 이전 계좌 대비 -3% 하락 시 다음 계좌에서 매수
- 동일 금액으로 매수 (물타기 금지)
- 반등 시 단기 계좌 매도로 현금 흐름 창출

**파라미터:**
- 계좌 개수: 2~20개 (기본 7개)
- 하락 기준: 추가 매수 기준 (기본 3%)
- 목표 수익률: No.1 계좌 목표 (기본 10%)

**적합한 자산:**
- 지수 ETF (SPY, QQQ 등)
- 배당 우량주
- 망할 확률이 낮은 안정적 자산
'''
            }
        }

        strategies = {}
        for name in cls._strategies.keys():
            strategies[name] = strategy_info.get(name, {
                'korean_name': name,
                'description': '전략 설명 없음',
                'detailed_description': '상세 설명이 없습니다.'
            })

        return strategies

    @classmethod
    def is_registered(cls, name: str) -> bool:
        """Check if strategy is registered"""
        return name in cls._strategies


# Register built-in strategies
StrategyRegistry.register('dca', DCAStrategy)
StrategyRegistry.register('sma_crossover', SMACrossoverStrategy)
StrategyRegistry.register('rsi', RSIStrategy)
StrategyRegistry.register('buy_hold', BuyHoldStrategy)
StrategyRegistry.register('infinite_buy', InfiniteBuyStrategy)
StrategyRegistry.register('seven_split', SevenSplitStrategy)
