/**
 * Chart.js를 사용한 차트 시각화
 */

let equityChart = null;
let drawdownChart = null;

const charts = {
    /**
     * 자산 곡선 차트 생성 또는 업데이트
     */
    renderEquityCurve(equityCurve) {
        const ctx = document.getElementById('equityChart').getContext('2d');

        // 데이터 준비
        const labels = equityCurve.map(point => {
            const date = new Date(point.timestamp);
            return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
        });

        const values = equityCurve.map(point => point.value);

        // 기존 차트 제거
        if (equityChart) {
            equityChart.destroy();
        }

        // Create gradient
        const gradient = ctx.createLinearGradient(0, 0, 0, 400);
        gradient.addColorStop(0, 'rgba(0, 0, 0, 0.05)');
        gradient.addColorStop(1, 'rgba(0, 0, 0, 0)');

        // 새 차트 생성
        equityChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: '포트폴리오 가치',
                    data: values,
                    borderColor: 'hsl(240 5.9% 10%)',
                    backgroundColor: gradient,
                    borderWidth: 1.5,
                    tension: 0.4,
                    fill: true,
                    pointRadius: 0,
                    pointHoverRadius: 4,
                    pointHoverBackgroundColor: 'hsl(240 5.9% 10%)',
                    pointHoverBorderColor: '#fff',
                    pointHoverBorderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    },
                    tooltip: {
                        mode: 'index',
                        intersect: false,
                        backgroundColor: 'rgba(0, 0, 0, 0.8)',
                        padding: 8,
                        cornerRadius: 4,
                        bodyFont: {
                            size: 11
                        },
                        callbacks: {
                            label: function(context) {
                                return '가치: $' + context.parsed.y.toLocaleString('en-US', {
                                    minimumFractionDigits: 0,
                                    maximumFractionDigits: 0
                                });
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        display: true,
                        grid: {
                            display: false
                        },
                        ticks: {
                            maxTicksLimit: 6,
                            color: '#6b7280',
                            font: {
                                size: 10
                            }
                        }
                    },
                    y: {
                        display: true,
                        grid: {
                            color: 'rgba(0, 0, 0, 0.05)',
                            drawBorder: false
                        },
                        ticks: {
                            callback: function(value) {
                                return '$' + (value / 1000).toFixed(0) + 'k';
                            },
                            color: '#6b7280',
                            font: {
                                size: 10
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

        // Also render drawdown chart
        this.renderDrawdown(equityCurve);
    },

    /**
     * Drawdown 차트 생성 또는 업데이트
     */
    renderDrawdown(equityCurve) {
        const ctx = document.getElementById('drawdownChart').getContext('2d');

        // Calculate drawdown
        const values = equityCurve.map(point => point.value);
        let peak = values[0];
        const drawdowns = values.map(value => {
            if (value > peak) {
                peak = value;
            }
            return ((value - peak) / peak) * 100;
        });

        const labels = equityCurve.map(point => {
            const date = new Date(point.timestamp);
            return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
        });

        // 기존 차트 제거
        if (drawdownChart) {
            drawdownChart.destroy();
        }

        // Create gradient
        const gradient = ctx.createLinearGradient(0, 0, 0, 400);
        gradient.addColorStop(0, 'rgba(239, 68, 68, 0.1)');
        gradient.addColorStop(1, 'rgba(239, 68, 68, 0.02)');

        // 새 차트 생성
        drawdownChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: '낙폭',
                    data: drawdowns,
                    borderColor: 'hsl(0 84.2% 60.2%)',
                    backgroundColor: gradient,
                    borderWidth: 1.5,
                    tension: 0.4,
                    fill: true,
                    pointRadius: 0,
                    pointHoverRadius: 4,
                    pointHoverBackgroundColor: 'hsl(0 84.2% 60.2%)',
                    pointHoverBorderColor: '#fff',
                    pointHoverBorderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    },
                    tooltip: {
                        mode: 'index',
                        intersect: false,
                        backgroundColor: 'rgba(0, 0, 0, 0.8)',
                        padding: 8,
                        cornerRadius: 4,
                        bodyFont: {
                            size: 11
                        },
                        callbacks: {
                            label: function(context) {
                                return '낙폭: ' + context.parsed.y.toFixed(2) + '%';
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        display: true,
                        grid: {
                            display: false
                        },
                        ticks: {
                            maxTicksLimit: 6,
                            color: '#6b7280',
                            font: {
                                size: 10
                            }
                        }
                    },
                    y: {
                        display: true,
                        grid: {
                            color: 'rgba(0, 0, 0, 0.05)',
                            drawBorder: false
                        },
                        ticks: {
                            callback: function(value) {
                                return value.toFixed(1) + '%';
                            },
                            color: '#6b7280',
                            font: {
                                size: 10
                            }
                        },
                        max: 0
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
