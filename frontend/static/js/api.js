/**
 * 백엔드와 상호작용하는 API 클라이언트
 */

const API_BASE = '/api/v1';

const api = {
    /**
     * 사용 가능한 종목 심볼 가져오기
     */
    async getSymbols() {
        const response = await fetch(`${API_BASE}/data/symbols`);
        if (!response.ok) {
            throw new Error('종목 목록을 가져오는데 실패했습니다');
        }
        return response.json();
    },

    /**
     * 사용 가능한 전략 가져오기
     */
    async getStrategies() {
        const response = await fetch(`${API_BASE}/strategies`);
        if (!response.ok) {
            throw new Error('전략 목록을 가져오는데 실패했습니다');
        }
        return response.json();
    },

    /**
     * 백테스트 실행
     */
    async runBacktest(config) {
        const response = await fetch(`${API_BASE}/backtest/run`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(config),
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || '백테스트 실행에 실패했습니다');
        }

        return response.json();
    }
};
