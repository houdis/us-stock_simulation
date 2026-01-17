/**
 * Chart.js를 사용한 차트 시각화
 */

let equityChart = null;

const charts = {
    /**
     * 자산 곡선 차트 생성 또는 업데이트
     */
    renderEquityCurve(equityCurve) {
        const ctx = document.getElementById('equityChart').getContext('2d');

        // 데이터 준비
        const labels = equityCurve.map(point => {
            const date = new Date(point.timestamp);
            return date.toLocaleDateString('ko-KR');
        });

        const values = equityCurve.map(point => point.value);

        // 기존 차트 제거
        if (equityChart) {
            equityChart.destroy();
        }

        // 새 차트 생성
        equityChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: '포트폴리오 가치',
                    data: values,
                    borderColor: '#3498db',
                    backgroundColor: 'rgba(52, 152, 219, 0.1)',
                    borderWidth: 2,
                    tension: 0.1,
                    fill: true
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                plugins: {
                    legend: {
                        display: false
                    },
                    tooltip: {
                        mode: 'index',
                        intersect: false,
                        callbacks: {
                            label: function(context) {
                                return '가치: $' + context.parsed.y.toLocaleString('ko-KR', {
                                    minimumFractionDigits: 2,
                                    maximumFractionDigits: 2
                                });
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        display: true,
                        title: {
                            display: true,
                            text: '날짜'
                        },
                        ticks: {
                            maxTicksLimit: 10
                        }
                    },
                    y: {
                        display: true,
                        title: {
                            display: true,
                            text: '포트폴리오 가치 ($)'
                        },
                        ticks: {
                            callback: function(value) {
                                return '$' + value.toLocaleString();
                            }
                        }
                    }
                },
                interaction: {
                    mode: 'nearest',
                    axis: 'x',
                    intersect: false
                }
            }
        });
    }
};
