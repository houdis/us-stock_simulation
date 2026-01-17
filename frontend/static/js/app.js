/**
 * 메인 애플리케이션 로직
 */

// 전역 변수: 전략 정보 저장
let strategiesData = {};

// 앱 초기화
document.addEventListener('DOMContentLoaded', async () => {
    await loadSymbols();
    await loadStrategies();
    setupFormSubmission();
    setupStrategyChange();
    setupModal();
});

/**
 * 사용 가능한 종목을 드롭다운에 로드
 */
async function loadSymbols() {
    try {
        const symbols = await api.getSymbols();

        // 모든 종목 선택 요소 업데이트
        const selects = [
            document.getElementById('symbol'),
            document.getElementById('technicalSymbol'),
            document.getElementById('buyHoldSymbol'),
            document.getElementById('infiniteBuySymbol'),
            document.getElementById('sevenSplitSymbol')
        ];

        selects.forEach(select => {
            if (select) {
                select.innerHTML = '';
                symbols.forEach(symbol => {
                    const option = document.createElement('option');
                    option.value = symbol;
                    option.textContent = symbol;
                    select.appendChild(option);
                });

                // 기본값을 AAPL로 설정
                if (symbols.includes('AAPL')) {
                    select.value = 'AAPL';
                }
            }
        });
    } catch (error) {
        showError('종목 로드 실패: ' + error.message);
    }
}

/**
 * 사용 가능한 전략을 드롭다운에 로드
 */
async function loadStrategies() {
    try {
        const strategies = await api.getStrategies();
        const select = document.getElementById('strategyType');

        select.innerHTML = '';

        // 전역 변수에 전략 정보 저장
        strategiesData = strategies;

        // 전략 드롭다운 채우기
        for (const [key, info] of Object.entries(strategies)) {
            const option = document.createElement('option');
            option.value = key;
            option.textContent = info.korean_name || key;
            select.appendChild(option);
        }

        // 기본 전략 선택
        if (strategies['dca']) {
            select.value = 'dca';
            updateStrategyFields('dca');
        }
    } catch (error) {
        showError('전략 로드 실패: ' + error.message);
    }
}

/**
 * 전략 변경 시 필드 업데이트
 */
function setupStrategyChange() {
    const select = document.getElementById('strategyType');
    select.addEventListener('change', (e) => {
        updateStrategyFields(e.target.value);
    });
}

/**
 * 선택된 전략에 따라 필드 표시/숨김
 */
function updateStrategyFields(strategyType) {
    // 모든 전략 필드 숨기기
    document.getElementById('dcaFields').style.display = 'none';
    document.getElementById('technicalFields').style.display = 'none';
    document.getElementById('smaFields').style.display = 'none';
    document.getElementById('rsiFields').style.display = 'none';
    document.getElementById('buyHoldFields').style.display = 'none';
    document.getElementById('infiniteBuyFields').style.display = 'none';
    document.getElementById('sevenSplitFields').style.display = 'none';

    // 선택된 전략에 따라 필드 표시
    switch(strategyType) {
        case 'dca':
            document.getElementById('dcaFields').style.display = 'block';
            break;
        case 'sma_crossover':
            document.getElementById('technicalFields').style.display = 'block';
            document.getElementById('smaFields').style.display = 'block';
            break;
        case 'rsi':
            document.getElementById('technicalFields').style.display = 'block';
            document.getElementById('rsiFields').style.display = 'block';
            break;
        case 'buy_hold':
            document.getElementById('buyHoldFields').style.display = 'block';
            break;
        case 'infinite_buy':
            document.getElementById('infiniteBuyFields').style.display = 'block';
            break;
        case 'seven_split':
            document.getElementById('sevenSplitFields').style.display = 'block';
            break;
        case 'bollinger_bands':
        case 'momentum':
            document.getElementById('technicalFields').style.display = 'block';
            break;
    }
}

/**
 * 모달 설정
 */
function setupModal() {
    const modal = document.getElementById('strategyModal');
    const btn = document.getElementById('strategyInfoBtn');
    const closeBtn = document.querySelector('.modal-close');

    // ? 버튼 클릭 시 모달 열기
    btn.addEventListener('click', () => {
        const strategyType = document.getElementById('strategyType').value;
        if (strategyType && strategiesData[strategyType]) {
            showStrategyInfo(strategyType);
        }
    });

    // X 버튼 클릭 시 모달 닫기
    closeBtn.addEventListener('click', () => {
        modal.style.display = 'none';
    });

    // 모달 외부 클릭 시 모달 닫기
    window.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal.style.display = 'none';
        }
    });
}

/**
 * 전략 설명 모달 표시
 */
function showStrategyInfo(strategyType) {
    const info = strategiesData[strategyType];
    if (!info) return;

    const modal = document.getElementById('strategyModal');
    const title = document.getElementById('modalTitle');
    const description = document.getElementById('modalDescription');

    title.textContent = info.korean_name || strategyType;

    // Markdown 스타일 텍스트를 HTML로 변환 (간단한 버전)
    let htmlContent = info.detailed_description
        .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
        .replace(/^- (.+)$/gm, '<li>$1</li>')
        .replace(/\n\n/g, '</p><p>')
        .replace(/^(.+)$/gm, '<p>$1</p>');

    // li 태그들을 ul로 감싸기
    htmlContent = htmlContent.replace(/(<li>.*<\/li>)/s, '<ul>$1</ul>');

    description.innerHTML = htmlContent;
    modal.style.display = 'block';
}

/**
 * 폼 제출 핸들러 설정
 */
function setupFormSubmission() {
    const form = document.getElementById('backtestForm');
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        await runBacktest();
    });
}

/**
 * 폼 데이터로 백테스트 실행
 */
async function runBacktest() {
    // 이전 결과 및 에러 숨기기
    document.getElementById('results').style.display = 'none';
    document.getElementById('error').style.display = 'none';

    // 로딩 표시
    document.getElementById('loading').style.display = 'block';
    document.getElementById('runButton').disabled = true;

    try {
        // 폼 데이터 가져오기
        const formData = new FormData(document.getElementById('backtestForm'));
        const strategyType = formData.get('strategyType');

        // 전략별 파라미터 구성
        let parameters = {};

        switch(strategyType) {
            case 'dca':
                parameters = {
                    symbol: formData.get('symbol'),
                    investment_amount: parseFloat(formData.get('investmentAmount')),
                    interval: formData.get('interval')
                };
                break;
            case 'sma_crossover':
                parameters = {
                    symbol: formData.get('technicalSymbol'),
                    short_window: parseInt(formData.get('shortWindow')),
                    long_window: parseInt(formData.get('longWindow'))
                };
                break;
            case 'rsi':
                parameters = {
                    symbol: formData.get('technicalSymbol'),
                    period: parseInt(formData.get('rsiPeriod')),
                    oversold: parseInt(formData.get('oversold')),
                    overbought: parseInt(formData.get('overbought'))
                };
                break;
            case 'buy_hold':
                parameters = {
                    symbol: formData.get('buyHoldSymbol')
                };
                break;
            case 'infinite_buy':
                parameters = {
                    symbol: formData.get('infiniteBuySymbol'),
                    n_splits: parseInt(formData.get('nSplits')),
                    target_profit: parseFloat(formData.get('targetProfit')) / 100
                };
                break;
            case 'seven_split':
                parameters = {
                    symbol: formData.get('sevenSplitSymbol'),
                    n_accounts: parseInt(formData.get('nAccounts')),
                    drop_threshold: parseFloat(formData.get('dropThreshold')) / 100,
                    account1_target: parseFloat(formData.get('account1Target')) / 100
                };
                break;
            default:
                parameters = {
                    symbol: formData.get('technicalSymbol')
                };
        }

        // 요청 설정 구성
        const config = {
            strategy: {
                strategy_type: strategyType,
                parameters: parameters
            },
            start_date: formData.get('startDate'),
            end_date: formData.get('endDate'),
            initial_capital: parseFloat(formData.get('initialCapital'))
        };

        // 백테스트 실행
        const result = await api.runBacktest(config);

        // 결과 표시
        displayResults(result);

    } catch (error) {
        showError(error.message);
    } finally {
        // 로딩 숨기기
        document.getElementById('loading').style.display = 'none';
        document.getElementById('runButton').disabled = false;
    }
}

/**
 * 백테스트 결과 표시
 */
function displayResults(result) {
    if (!result.success) {
        showError(result.error);
        return;
    }

    const metrics = result.metrics;

    // 지표 카드 업데이트
    document.getElementById('totalReturn').textContent =
        (metrics.total_return * 100).toFixed(2) + '%';
    document.getElementById('annualizedReturn').textContent =
        (metrics.annualized_return * 100).toFixed(2) + '%';
    document.getElementById('maxDrawdown').textContent =
        (metrics.max_drawdown * 100).toFixed(2) + '%';
    document.getElementById('sharpeRatio').textContent =
        metrics.sharpe_ratio.toFixed(2);
    document.getElementById('finalValue').textContent =
        '$' + metrics.final_value.toLocaleString('ko-KR', {minimumFractionDigits: 2, maximumFractionDigits: 2});
    document.getElementById('totalTrades').textContent =
        metrics.total_trades;

    // 자산 곡선 렌더링
    charts.renderEquityCurve(result.equity_curve);

    // 거래 내역 테이블 렌더링
    renderTradesTable(result.trades);

    // 결과 섹션 표시
    document.getElementById('results').style.display = 'block';

    // 결과로 스크롤
    document.getElementById('results').scrollIntoView({ behavior: 'smooth' });
}

/**
 * 거래 내역 테이블 렌더링
 */
function renderTradesTable(trades) {
    const tbody = document.getElementById('tradesBody');
    tbody.innerHTML = '';

    const sideTranslation = {
        'buy': '매수',
        'sell': '매도'
    };

    trades.forEach(trade => {
        const row = document.createElement('tr');

        const date = new Date(trade.timestamp);
        const dateStr = date.toLocaleDateString('ko-KR');

        row.innerHTML = `
            <td>${dateStr}</td>
            <td>${trade.symbol}</td>
            <td class="${trade.side}">${sideTranslation[trade.side] || trade.side.toUpperCase()}</td>
            <td>${trade.quantity.toFixed(4)}</td>
            <td>$${trade.price.toFixed(2)}</td>
            <td>$${trade.value.toFixed(2)}</td>
        `;

        tbody.appendChild(row);
    });
}

/**
 * 에러 메시지 표시
 */
function showError(message) {
    const errorDiv = document.getElementById('error');
    errorDiv.textContent = '오류: ' + message;
    errorDiv.style.display = 'block';
}
