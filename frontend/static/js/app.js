/**
 * Main application logic
 */

// Global variables
let strategiesData = {};
let currentResults = null;

// App initialization
document.addEventListener('DOMContentLoaded', async () => {
    await loadSymbols();
    await loadStrategies();
    setupNavigation();
    setupStrategyNavigation();
    setupSettingsPanel();
    setupFormSubmission();
    setupStrategyChange();
    setupModal();
    setupTimeFilters();
});

/**
 * Load available symbols into dropdowns
 */
async function loadSymbols() {
    try {
        const symbols = await api.getSymbols();

        // Update all symbol select elements
        const selects = [
            document.getElementById('symbol'),
            document.getElementById('technicalSymbol'),
            document.getElementById('buyHoldSymbol'),
            document.getElementById('infiniteBuySymbol'),
            document.getElementById('sevenSplitSymbol'),
            document.getElementById('headerSymbol')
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

                // Set default to AAPL
                if (symbols.includes('AAPL')) {
                    select.value = 'AAPL';
                }
            }
        });

        // Sync header symbol with strategy fields
        setupSymbolSync();
    } catch (error) {
        showError('Failed to load symbols: ' + error.message);
    }
}

/**
 * Load available strategies into dropdown
 */
async function loadStrategies() {
    try {
        const strategies = await api.getStrategies();
        const select = document.getElementById('strategyType');

        select.innerHTML = '';

        // Store strategies data globally
        strategiesData = strategies;

        // Populate strategy dropdown
        for (const [key, info] of Object.entries(strategies)) {
            const option = document.createElement('option');
            option.value = key;
            option.textContent = info.korean_name || key;
            select.appendChild(option);
        }

        // Set default strategy
        if (strategies['dca']) {
            select.value = 'dca';
            updateStrategyFields('dca');
        }

        // Populate strategy library page
        populateStrategyLibrary(strategies);
    } catch (error) {
        showError('Failed to load strategies: ' + error.message);
    }
}

/**
 * Setup navigation between pages
 */
function setupNavigation() {
    const navItems = document.querySelectorAll('.nav-item[data-page]');
    const pages = document.querySelectorAll('.page');

    console.log('Setting up navigation. Nav items:', navItems.length, 'Pages:', pages.length);

    navItems.forEach((item, index) => {
        const targetPage = item.getAttribute('data-page');
        console.log(`Nav item ${index}: data-page="${targetPage}"`);

        item.addEventListener('click', (e) => {
            e.preventDefault();
            console.log('Clicked nav item:', targetPage);

            // Update active nav item (only for page items)
            navItems.forEach(nav => nav.classList.remove('active'));
            item.classList.add('active');

            // Show target page
            pages.forEach(page => {
                const pageId = page.id;
                console.log(`Checking page: ${pageId} vs ${targetPage}Page`);

                if (pageId === targetPage + 'Page') {
                    page.style.display = 'block';
                    page.classList.add('active');
                    console.log('Showing page:', pageId);
                } else {
                    page.style.display = 'none';
                    page.classList.remove('active');
                }
            });
        });
    });
}

/**
 * Setup strategy navigation (sidebar strategy items)
 */
function setupStrategyNavigation() {
    const strategyItems = document.querySelectorAll('.strategy-item');
    const strategySelect = document.getElementById('strategyType');
    const headerSymbolSelect = document.getElementById('headerSymbol');

    strategyItems.forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            const strategyType = item.getAttribute('data-strategy');

            console.log('Clicked strategy:', strategyType);

            // Update active state (only for strategy items)
            strategyItems.forEach(s => s.classList.remove('active'));
            item.classList.add('active');

            // Update strategy dropdown
            if (strategySelect && strategyType) {
                strategySelect.value = strategyType;
                updateStrategyFields(strategyType);

                // Sync header symbol with strategy's symbol field
                syncSymbolToHeader(strategyType);
            }
        });
    });
}

/**
 * Sync symbol field to header based on strategy type
 */
function syncSymbolToHeader(strategyType) {
    const headerSymbol = document.getElementById('headerSymbol');
    let symbolValue = 'AAPL'; // default

    switch(strategyType) {
        case 'dca':
            symbolValue = document.getElementById('symbol')?.value || 'AAPL';
            break;
        case 'buy_hold':
            symbolValue = document.getElementById('buyHoldSymbol')?.value || 'AAPL';
            break;
        case 'infinite_buy':
            symbolValue = document.getElementById('infiniteBuySymbol')?.value || 'AAPL';
            break;
        case 'seven_split':
            symbolValue = document.getElementById('sevenSplitSymbol')?.value || 'AAPL';
            break;
        default:
            symbolValue = document.getElementById('technicalSymbol')?.value || 'AAPL';
    }

    if (headerSymbol) {
        headerSymbol.value = symbolValue;
    }
}

/**
 * Setup settings panel open/close
 */
function setupSettingsPanel() {
    const settingsBtn = document.getElementById('settingsBtn');
    const settingsPanel = document.getElementById('settingsPanel');
    const closeBtn = document.getElementById('closeSettings');

    settingsBtn.addEventListener('click', () => {
        settingsPanel.classList.add('open');
    });

    closeBtn.addEventListener('click', () => {
        settingsPanel.classList.remove('open');
    });

    // Close on click outside
    document.addEventListener('click', (e) => {
        if (!settingsPanel.contains(e.target) &&
            e.target !== settingsBtn &&
            !settingsBtn.contains(e.target) &&
            settingsPanel.classList.contains('open')) {
            settingsPanel.classList.remove('open');
        }
    });
}

/**
 * Sync header symbol selector with strategy fields
 */
function setupSymbolSync() {
    const headerSymbol = document.getElementById('headerSymbol');
    const strategyType = document.getElementById('strategyType');

    // Update strategy fields when header symbol changes
    headerSymbol.addEventListener('change', (e) => {
        const symbol = e.target.value;
        const strategy = strategyType.value;

        // Update appropriate symbol field based on strategy
        if (strategy === 'dca') {
            document.getElementById('symbol').value = symbol;
        } else if (strategy === 'buy_hold') {
            document.getElementById('buyHoldSymbol').value = symbol;
        } else if (strategy === 'infinite_buy') {
            document.getElementById('infiniteBuySymbol').value = symbol;
        } else if (strategy === 'seven_split') {
            document.getElementById('sevenSplitSymbol').value = symbol;
        } else {
            document.getElementById('technicalSymbol').value = symbol;
        }
    });

    // Update header symbol when strategy symbol fields change
    const symbolFields = [
        'symbol', 'technicalSymbol', 'buyHoldSymbol',
        'infiniteBuySymbol', 'sevenSplitSymbol'
    ];

    symbolFields.forEach(fieldId => {
        const field = document.getElementById(fieldId);
        if (field) {
            field.addEventListener('change', (e) => {
                headerSymbol.value = e.target.value;
            });
        }
    });
}

/**
 * Setup strategy change handler
 */
function setupStrategyChange() {
    const select = document.getElementById('strategyType');
    select.addEventListener('change', (e) => {
        updateStrategyFields(e.target.value);

        // Sync header symbol with new strategy's symbol field
        const headerSymbol = document.getElementById('headerSymbol').value;
        if (e.target.value === 'dca') {
            document.getElementById('symbol').value = headerSymbol;
        } else if (e.target.value === 'buy_hold') {
            document.getElementById('buyHoldSymbol').value = headerSymbol;
        } else if (e.target.value === 'infinite_buy') {
            document.getElementById('infiniteBuySymbol').value = headerSymbol;
        } else if (e.target.value === 'seven_split') {
            document.getElementById('sevenSplitSymbol').value = headerSymbol;
        } else {
            document.getElementById('technicalSymbol').value = headerSymbol;
        }
    });
}

/**
 * Update displayed strategy fields based on selection
 */
function updateStrategyFields(strategyType) {
    // Hide all strategy fields
    document.getElementById('dcaFields').style.display = 'none';
    document.getElementById('technicalFields').style.display = 'none';
    document.getElementById('smaFields').style.display = 'none';
    document.getElementById('rsiFields').style.display = 'none';
    document.getElementById('buyHoldFields').style.display = 'none';
    document.getElementById('infiniteBuyFields').style.display = 'none';
    document.getElementById('sevenSplitFields').style.display = 'none';

    // Show fields for selected strategy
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
 * Setup modal for strategy info
 */
function setupModal() {
    const modal = document.getElementById('strategyModal');
    const closeBtn = document.querySelector('.modal-close');

    // Close modal
    closeBtn.addEventListener('click', () => {
        modal.style.display = 'none';
    });

    // Close on outside click
    window.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal.style.display = 'none';
        }
    });
}

/**
 * Show strategy info modal
 */
function showStrategyInfo(strategyType) {
    const info = strategiesData[strategyType];
    if (!info) return;

    const modal = document.getElementById('strategyModal');
    const title = document.getElementById('modalTitle');
    const description = document.getElementById('modalDescription');

    title.textContent = info.korean_name || strategyType;

    // Convert markdown-style text to HTML
    let htmlContent = info.detailed_description
        .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
        .replace(/^- (.+)$/gm, '<li>$1</li>')
        .replace(/\n\n/g, '</p><p>')
        .replace(/^(.+)$/gm, '<p>$1</p>');

    // Wrap li tags in ul
    htmlContent = htmlContent.replace(/(<li>.*<\/li>)/s, '<ul>$1</ul>');

    description.innerHTML = htmlContent;
    modal.style.display = 'block';
}

/**
 * Populate strategy library page
 */
function populateStrategyLibrary(strategies) {
    const list = document.getElementById('strategiesList');
    list.innerHTML = '';

    for (const [key, info] of Object.entries(strategies)) {
        const card = document.createElement('div');
        card.className = 'strategy-card';
        card.innerHTML = `
            <h3>${info.korean_name || key}</h3>
            <p>${info.description || 'No description available'}</p>
        `;

        card.addEventListener('click', () => {
            showStrategyInfo(key);
        });

        list.appendChild(card);
    }
}

/**
 * Setup time period filter buttons
 */
function setupTimeFilters() {
    const timeButtons = document.querySelectorAll('.time-btn');

    timeButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            // Update active state
            timeButtons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            // Filter chart data if results exist
            const period = btn.getAttribute('data-period');
            if (currentResults && currentResults.equity_curve) {
                filterChartByPeriod(period);
            }
        });
    });
}

/**
 * Filter chart data by time period
 */
function filterChartByPeriod(period) {
    if (!currentResults || !currentResults.equity_curve) return;

    const fullData = currentResults.equity_curve;
    let filteredData = fullData;

    if (period !== 'ALL') {
        const now = new Date(fullData[fullData.length - 1].timestamp);
        let cutoffDate = new Date(now);

        switch(period) {
            case '1M':
                cutoffDate.setMonth(cutoffDate.getMonth() - 1);
                break;
            case '3M':
                cutoffDate.setMonth(cutoffDate.getMonth() - 3);
                break;
            case '6M':
                cutoffDate.setMonth(cutoffDate.getMonth() - 6);
                break;
            case '1Y':
                cutoffDate.setFullYear(cutoffDate.getFullYear() - 1);
                break;
        }

        filteredData = fullData.filter(point =>
            new Date(point.timestamp) >= cutoffDate
        );
    }

    charts.renderEquityCurve(filteredData);
}

/**
 * Setup form submission handler
 */
function setupFormSubmission() {
    const form = document.getElementById('backtestForm');
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        await runBacktest();
    });
}

/**
 * Run backtest with form data
 */
async function runBacktest() {
    // Hide previous results and errors
    document.getElementById('results').style.display = 'none';
    document.getElementById('error').style.display = 'none';

    // Show loading
    document.getElementById('loading').style.display = 'block';
    document.getElementById('runButton').disabled = true;

    // Close settings panel
    document.getElementById('settingsPanel').classList.remove('open');

    try {
        // Get form data
        const formData = new FormData(document.getElementById('backtestForm'));

        // Get strategyType from header select (not in form)
        const strategyType = document.getElementById('strategyType').value;

        if (!strategyType) {
            showError('Please select a strategy');
            return;
        }

        // Build strategy parameters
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

        // Build request config
        const config = {
            strategy: {
                strategy_type: strategyType,
                parameters: parameters
            },
            start_date: formData.get('startDate'),
            end_date: formData.get('endDate'),
            initial_capital: parseFloat(formData.get('initialCapital'))
        };

        // Debug: Log request config
        console.log('Backtest request config:', JSON.stringify(config, null, 2));

        // Validate required fields
        if (!config.start_date || !config.end_date || !config.initial_capital) {
            showError('Please fill in all required fields (dates and initial capital)');
            return;
        }

        // Run backtest
        const result = await api.runBacktest(config);

        // Store results
        currentResults = result;

        // Display results
        displayResults(result);

    } catch (error) {
        console.error('Backtest error:', error);
        showError(error.message || String(error));
        // Hide loading on error
        document.getElementById('loading').style.display = 'none';
        document.getElementById('runButton').disabled = false;
    } finally {
        // Re-enable button if not already done
        if (document.getElementById('loading').style.display === 'block') {
            document.getElementById('loading').style.display = 'none';
            document.getElementById('runButton').disabled = false;
        }
    }
}

/**
 * Display backtest results
 */
function displayResults(result) {
    if (!result || !result.metrics) {
        showError('Invalid result data received');
        return;
    }

    const metrics = result.metrics;

    // Update performance summary
    document.getElementById('initialCapital').textContent =
        '$' + metrics.initial_capital.toLocaleString('en-US', {
            minimumFractionDigits: 2,
            maximumFractionDigits: 2
        });

    const finalValue = metrics.final_value;
    const totalReturn = metrics.total_return * 100;
    const totalReturnElement = document.getElementById('totalReturn');

    document.getElementById('finalValue').textContent =
        '$' + finalValue.toLocaleString('en-US', {
            minimumFractionDigits: 2,
            maximumFractionDigits: 2
        });

    totalReturnElement.textContent = totalReturn.toFixed(2) + '%';
    if (totalReturn >= 0) {
        totalReturnElement.style.color = 'hsl(142.1 76.2% 36.3%)';
        totalReturnElement.parentElement.style.borderLeft = '3px solid hsl(142.1 76.2% 36.3%)';
    } else {
        totalReturnElement.style.color = 'hsl(0 84.2% 60.2%)';
        totalReturnElement.parentElement.style.borderLeft = '3px solid hsl(0 84.2% 60.2%)';
    }

    // Update metrics cards with color coding
    const annualizedReturn = metrics.annualized_return * 100;
    const annualizedElement = document.getElementById('annualizedReturn');
    annualizedElement.textContent = annualizedReturn.toFixed(2) + '%';
    annualizedElement.style.color = annualizedReturn >= 0 ? 'hsl(142.1 76.2% 36.3%)' : 'hsl(0 84.2% 60.2%)';

    document.getElementById('maxDrawdown').textContent =
        (metrics.max_drawdown * 100).toFixed(2) + '%';

    document.getElementById('sharpeRatio').textContent =
        metrics.sharpe_ratio.toFixed(2);

    document.getElementById('volatility').textContent =
        (metrics.volatility * 100).toFixed(2) + '%';

    document.getElementById('winRate').textContent =
        (metrics.win_rate * 100).toFixed(1) + '%';

    document.getElementById('totalTrades').textContent =
        metrics.total_trades;

    // Update period info
    const formData = new FormData(document.getElementById('backtestForm'));
    const periodInfo = `${formData.get('startDate')} to ${formData.get('endDate')}`;
    document.getElementById('periodInfo').textContent = periodInfo;

    // Render equity curve
    charts.renderEquityCurve(result.equity_curve);

    // Render trades table
    renderTradesTable(result.trades);

    // Show results section
    document.getElementById('results').style.display = 'block';

    // Scroll to results
    document.getElementById('results').scrollIntoView({ behavior: 'smooth' });
}

/**
 * Render trades table
 */
function renderTradesTable(trades) {
    const tbody = document.getElementById('tradesBody');
    tbody.innerHTML = '';

    const sideTranslation = {
        'buy': 'BUY',
        'sell': 'SELL'
    };

    trades.forEach(trade => {
        const row = document.createElement('tr');

        const date = new Date(trade.timestamp);
        const dateStr = date.toLocaleDateString('en-US');

        const sideClass = trade.side === 'buy' ? 'text-green' : 'text-red';

        row.innerHTML = `
            <td>${dateStr}</td>
            <td><strong>${trade.symbol}</strong></td>
            <td class="${sideClass}">${sideTranslation[trade.side] || trade.side.toUpperCase()}</td>
            <td>${trade.quantity.toFixed(4)}</td>
            <td>$${trade.price.toFixed(2)}</td>
            <td>$${trade.value.toFixed(2)}</td>
        `;

        tbody.appendChild(row);
    });
}

/**
 * Show error message
 */
function showError(message) {
    const errorDiv = document.getElementById('error');
    errorDiv.textContent = 'Error: ' + message;
    errorDiv.style.display = 'block';
}
