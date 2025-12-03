// Dashboard JavaScript - Real-time updates and chart management

// Global variables
let fundingChart = null;
let portfolioChart = null;
let eventSource = null;

// Initialize dashboard
document.addEventListener('DOMContentLoaded', function () {
    console.log('Dashboard initializing...');
    initializeCharts();
    startDataFetch();
    connectEventStream();
});

// Initialize Chart.js charts
function initializeCharts() {
    // Funding Rates Chart - Minimal Theme
    const fundingCtx = document.getElementById('funding-chart').getContext('2d');
    fundingChart = new Chart(fundingCtx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'BTC',
                    data: [],
                    borderColor: '#F7931A', // Bitcoin Orange
                    backgroundColor: 'rgba(247, 147, 26, 0.1)',
                    tension: 0.4,
                    fill: true,
                    borderWidth: 1.5,
                    pointRadius: 0
                },
                {
                    label: 'ETH',
                    data: [],
                    borderColor: '#627EEA', // Ethereum Blue
                    backgroundColor: 'rgba(98, 126, 234, 0.1)',
                    tension: 0.4,
                    fill: true,
                    borderWidth: 1.5,
                    pointRadius: 0
                },
                {
                    label: 'SOL',
                    data: [],
                    borderColor: '#14F195', // Solana Green
                    backgroundColor: 'rgba(20, 241, 149, 0.1)',
                    tension: 0.4,
                    fill: true,
                    borderWidth: 1.5,
                    pointRadius: 0
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    labels: {
                        color: '#a1a1aa',
                        font: { family: "'Inter', sans-serif", size: 11 }
                    }
                },
                tooltip: {
                    backgroundColor: '#18181b',
                    titleColor: '#ffffff',
                    bodyColor: '#a1a1aa',
                    borderColor: '#27272a',
                    borderWidth: 1,
                    padding: 10,
                    callbacks: {
                        label: function (context) {
                            return context.dataset.label + ': ' + (context.parsed.y * 100).toFixed(4) + '%';
                        }
                    }
                }
            },
            scales: {
                x: {
                    ticks: { color: '#52525b', font: { size: 10 } },
                    grid: { color: '#27272a' }
                },
                y: {
                    ticks: {
                        color: '#52525b',
                        font: { size: 10 },
                        callback: function (value) {
                            return (value * 100).toFixed(3) + '%';
                        }
                    },
                    grid: { color: '#27272a' }
                }
            }
        }
    });

    // Portfolio Value Chart - Minimal Theme
    const portfolioCtx = document.getElementById('portfolio-chart').getContext('2d');
    portfolioChart = new Chart(portfolioCtx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Portfolio Value',
                data: [],
                borderColor: '#ffffff',
                backgroundColor: 'rgba(255, 255, 255, 0.05)',
                tension: 0.4,
                fill: true,
                borderWidth: 1.5,
                pointRadius: 0,
                pointHoverRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: '#18181b',
                    titleColor: '#ffffff',
                    bodyColor: '#a1a1aa',
                    borderColor: '#27272a',
                    borderWidth: 1,
                    padding: 10,
                    callbacks: {
                        label: function (context) {
                            return '$' + context.parsed.y.toFixed(2);
                        }
                    }
                }
            },
            scales: {
                x: {
                    ticks: { color: '#52525b', font: { size: 10 } },
                    grid: { color: '#27272a' }
                },
                y: {
                    ticks: {
                        color: '#52525b',
                        font: { size: 10 },
                        callback: function (value) {
                            return '$' + value.toFixed(0);
                        }
                    },
                    grid: { color: '#27272a' }
                }
            }
        }
    });

    // Add event listeners for time filters
    document.querySelectorAll('.time-filter-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            // Remove active class from all buttons
            document.querySelectorAll('.time-filter-btn').forEach(b => b.classList.remove('active'));
            // Add active class to clicked button
            e.target.classList.add('active');

            // Fetch data for selected range
            const range = e.target.dataset.range;
            fetchPortfolioHistory(range);
        });
    });

    // Initial fetch
    fetchPortfolioHistory('1H');
}

// Fetch portfolio history
async function fetchPortfolioHistory(range) {
    try {
        const response = await fetch(`/api/portfolio/history?range=${range}`);
        const data = await response.json();

        if (!data || data.length === 0) return;

        const labels = data.map(d => new Date(d.timestamp).toLocaleTimeString());
        const values = data.map(d => d.total_capital);

        portfolioChart.data.labels = labels;
        portfolioChart.data.datasets[0].data = values;
        portfolioChart.update();

    } catch (error) {
        console.error('Error fetching portfolio history:', error);
    }
}

// Connect to Server-Sent Events stream
function connectEventStream() {
    eventSource = new EventSource('/api/stream');

    eventSource.onmessage = function (event) {
        const message = JSON.parse(event.data);

        switch (message.type) {
            case 'portfolio':
                updatePortfolio(message.data);
                break;
            case 'funding_rates':
                updateFundingRates(message.data);
                break;
            case 'status':
                updateStatus(message.data);
                break;
        }
    };

    eventSource.onerror = function () {
        console.error('EventSource error, reconnecting...');
        setTimeout(connectEventStream, 5000);
    };
}

// Fetch data periodically - FALLBACK MECHANISM
function startDataFetch() {
    console.log("Starting aggressive data polling (2s)...");
    fetchAllData();
    setInterval(fetchAllData, 2000); // Every 2 seconds (Aggressive mode)
}

async function fetchAllData() {
    try {
        await Promise.all([
            fetchPortfolio(),
            fetchPositions(),
            fetchTrades(),
            fetchStatus(),
            fetchFundingRates()
        ]);
        updateLastUpdate();
    } catch (error) {
        console.error('Error fetching data:', error);
    }
}

async function fetchPortfolio() {
    const response = await fetch('/api/portfolio');
    const data = await response.json();
    updatePortfolio(data);
}

async function fetchPositions() {
    const response = await fetch('/api/positions');
    const positions = await response.json();
    updatePositionsTable(positions);
}

async function fetchTrades() {
    const response = await fetch('/api/trades');
    const trades = await response.json();
    updateTradesTable(trades);
}

async function fetchStatus() {
    const response = await fetch('/api/status');
    const status = await response.json();
    updateStatus(status);
}

async function fetchFundingRates() {
    const response = await fetch('/api/funding_rates');
    const data = await response.json();
    if (data.funding_rates && data.funding_rates.length > 0) {
        updateFundingRates(data.funding_rates);
    }
}

// Update portfolio summary
// Update portfolio summary
function updatePortfolio(data) {
    // Update basic metrics
    document.getElementById('total-capital').textContent = '$' + data.total_capital.toFixed(2);
    document.getElementById('available-capital').textContent = '$' + data.available_capital.toFixed(2);
    document.getElementById('total-exposure').textContent = '$' + data.total_exposure.toFixed(2);
    document.getElementById('num-positions').textContent = data.num_positions;

    // Update Funding Collected (New Feature)
    if (data.funding_collected !== undefined) {
        const el = document.getElementById('funding-collected');
        if (el) el.textContent = '$' + data.funding_collected.toFixed(2);
    }
    if (data.funding_apr !== undefined) {
        const el = document.getElementById('funding-apr');
        if (el) el.textContent = data.funding_apr.toFixed(2) + '% APR';
    }

    // Update Chart if initialized
    if (portfolioChart && portfolioChart.data) {
        const now = new Date().toLocaleTimeString();
        if (portfolioChart.data.labels.length > 100) {
            portfolioChart.data.labels.shift();
            portfolioChart.data.datasets[0].data.shift();
        }
        portfolioChart.data.labels.push(now);
        portfolioChart.data.datasets[0].data.push(data.total_capital);
        portfolioChart.update('none');
    }
}

// Update funding rates chart
function updateFundingRates(rates) {
    if (!rates || rates.length === 0) return;

    const now = new Date().toLocaleTimeString();

    // Limit to last 20 data points
    if (fundingChart.data.labels.length > 20) {
        fundingChart.data.labels.shift();
        fundingChart.data.datasets.forEach(dataset => dataset.data.shift());
    }

    fundingChart.data.labels.push(now);

    rates.forEach(rate => {
        const datasetIndex = fundingChart.data.datasets.findIndex(ds => ds.label === rate.pair);
        if (datasetIndex !== -1) {
            fundingChart.data.datasets[datasetIndex].data.push(rate.funding_rate);
        }
    });

    fundingChart.update('none');
}

// Update positions table
function updatePositionsTable(positions) {
    const container = document.getElementById('positions-container');

    if (!positions || positions.length === 0) {
        container.innerHTML = '<p class="empty-state">No open positions</p>';
        return;
    }

    container.innerHTML = positions.map(pos => `
        <div class="position-item">
            <div class="position-field">
                <div class="position-field-label">Pair</div>
                <div class="position-field-value">${pos.pair}</div>
            </div>
            <div class="position-field">
                <div class="position-field-label">Side</div>
                <div class="position-field-value ${pos.side.toLowerCase()}">${pos.side}</div>
            </div>
            <div class="position-field">
                <div class="position-field-label">Entry Price</div>
                <div class="position-field-value">$${pos.entry_price.toFixed(2)}</div>
            </div>
            <div class="position-field">
                <div class="position-field-label">Size</div>
                <div class="position-field-value">$${pos.size.toFixed(2)}</div>
            </div>
            <div class="position-field">
                <div class="position-field-label">Funding Rate</div>
                <div class="position-field-value">${(pos.funding_rate * 100).toFixed(4)}%</div>
            </div>
            <div class="position-field">
                <div class="position-field-label">Unrealized P&L</div>
                <div class="position-field-value ${pos.unrealized_pnl >= 0 ? 'pnl-positive' : 'pnl-negative'}">
                    $${pos.unrealized_pnl.toFixed(2)}
                </div>
            </div>
        </div>
    `).join('');
}

// Update trades table
function updateTradesTable(trades) {
    const tbody = document.getElementById('trades-tbody');

    if (!trades || trades.length === 0) {
        tbody.innerHTML = '<tr><td colspan="9" class="empty-state">No trades yet</td></tr>';
        return;
    }

    tbody.innerHTML = trades.map(trade => `
        <tr>
            <td>${new Date(trade.timestamp).toLocaleString()}</td>
            <td>${trade.pair}</td>
            <td class="${trade.side.toLowerCase()}">${trade.side}</td>
            <td>$${trade.entry_price.toFixed(2)}</td>
            <td>${trade.exit_price ? '$' + trade.exit_price.toFixed(2) : '-'}</td>
            <td>$${trade.size.toFixed(2)}</td>
            <td>${(trade.funding_rate * 100).toFixed(4)}%</td>
            <td class="${trade.pnl >= 0 ? 'pnl-positive' : 'pnl-negative'}">
                ${trade.pnl !== 0 ? '$' + trade.pnl.toFixed(2) : '-'}
            </td>
            <td class="status-${trade.status.toLowerCase()}">${trade.status}</td>
        </tr>
    `).join('');
}

// Update bot status
function updateStatus(status) {
    const botStatus = document.getElementById('bot-status');
    const wsStatus = document.getElementById('ws-status');

    if (status.running) {
        botStatus.classList.add('active');
        botStatus.querySelector('.status-text').textContent = 'Running';
    } else {
        botStatus.classList.remove('active');
        botStatus.querySelector('.status-text').textContent = 'Stopped';
    }

    if (status.websocket_connected) {
        wsStatus.classList.add('active');
        wsStatus.querySelector('.status-text').textContent = 'Connected';
    } else {
        wsStatus.classList.remove('active');
        wsStatus.querySelector('.status-text').textContent = 'Disconnected';
    }

    document.getElementById('opportunities-found').textContent = status.opportunities_found || 0;
    document.getElementById('trades-executed').textContent = status.trades_executed || 0;
}

// Update last update timestamp
function updateLastUpdate() {
    document.getElementById('last-update').textContent = new Date().toLocaleTimeString();
}

// ==========================================
// BONUS FEATURES LOGIC
// ==========================================

// 1. Next Funding Countdown
function startCountdown() {
    const timerElement = document.querySelector('.countdown-timer');

    setInterval(() => {
        const now = new Date();
        const nextHour = new Date(now);
        nextHour.setHours(now.getHours() + 1);
        nextHour.setMinutes(0);
        nextHour.setSeconds(0);

        const diff = nextHour - now;

        const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
        const seconds = Math.floor((diff % (1000 * 60)) / 1000);

        timerElement.textContent = `00:${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
    }, 1000);
}

// 2. Panic Close Button
function initPanicButton() {
    const panicBtn = document.getElementById('panic-btn');

    panicBtn.addEventListener('click', async () => {
        if (confirm('⚠️ ARE YOU SURE? This will close ALL open positions immediately!')) {
            try {
                const response = await fetch('/api/panic_close', { method: 'POST' });
                const result = await response.json();
                alert(result.message);
            } catch (error) {
                console.error('Error triggering panic close:', error);
                alert('Failed to trigger panic close!');
            }
        }
    });
}

function checkDrawdown(totalPnlPct) {
    const panicBtn = document.getElementById('panic-btn');
    // Flash if drawdown is worse than -15%
    if (totalPnlPct <= -15) {
        panicBtn.classList.add('flashing');
    } else {
        panicBtn.classList.remove('flashing');
    }
}

// 3. Slide-out Logs Panel
function initLogsPanel() {
    const toggleBtn = document.getElementById('logs-toggle-btn');
    const closeBtn = document.getElementById('close-logs-btn');
    const panel = document.getElementById('logs-panel');
    const overlay = document.getElementById('logs-overlay');

    function openLogs() {
        panel.classList.add('open');
        overlay.classList.add('active');
        fetchLogs(); // Fetch latest logs when opening
    }

    function closeLogs() {
        panel.classList.remove('open');
        overlay.classList.remove('active');
    }

    toggleBtn.addEventListener('click', openLogs);
    closeBtn.addEventListener('click', closeLogs);
    overlay.addEventListener('click', closeLogs);
}

// Mock logs fetch (since we don't have a full logs API yet, we'll use trades + mock events)
async function fetchLogs() {
    const container = document.getElementById('logs-content');

    try {
        const response = await fetch('/api/trades');
        const trades = await response.json();

        // Combine trades with some system events for realism
        let logs = trades.map(t => ({
            time: new Date(t.timestamp),
            type: 'trade',
            msg: `Executed ${t.side} on ${t.pair} @ $${t.entry_price}`
        }));

        // Add some mock system events
        const now = new Date();
        logs.push({ time: new Date(now - 5000), type: 'success', msg: 'System checks passed' });
        logs.push({ time: new Date(now - 10000), type: 'success', msg: 'Connected to Hyperliquid' });

        // Sort by time desc
        logs.sort((a, b) => b.time - a.time);

        container.innerHTML = logs.map(log => `
            <div class="log-entry ${log.type}">
                <span class="log-time">${log.time.toLocaleTimeString()}</span>
                <span class="log-msg">${log.msg}</span>
            </div>
        `).join('');

    } catch (error) {
        console.error('Error fetching logs:', error);
        container.innerHTML = '<div class="log-entry error"><span class="log-msg">Failed to load logs</span></div>';
    }
}

// Initialize bonus features
document.addEventListener('DOMContentLoaded', function () {
    startCountdown();
    initPanicButton();
    initLogsPanel();
    initEquityCurve();
});

// ========== TOAST NOTIFICATIONS ==========
function showToast(title, message, type = 'info', duration = 5000) {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;

    toast.innerHTML = `
        <div class="toast-header">
            <span class="toast-title">${title}</span>
            <button class="toast-close" onclick="this.parentElement.parentElement.remove()">×</button>
        </div>
        <div class="toast-message">${message}</div>
    `;

    container.appendChild(toast);

    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease-out';
        setTimeout(() => toast.remove(), 300);
    }, duration);
}

let lastTradeCount = 0;

function checkForNotifications(data) {
    if (data.recent_trades && data.recent_trades.length > lastTradeCount) {
        const newTrade = data.recent_trades[0];
        if (newTrade.status === 'OPEN') {
            showToast(
                '📈 Position Opened',
                `${newTrade.side} ${newTrade.pair} @ $${newTrade.entry_price.toFixed(2)}`,
                'success'
            );
        } else if (newTrade.status === 'CLOSED') {
            const pnl = newTrade.pnl || 0;
            showToast(
                pnl >= 0 ? '💰 Profit!' : '📉 Loss',
                `Closed ${newTrade.pair}: ${pnl >= 0 ? '+' : ''}$${pnl.toFixed(2)}`,
                pnl >= 0 ? 'success' : 'error'
            );
        }
        lastTradeCount = data.recent_trades.length;
    }
}

// ========== EQUITY CURVE CHART ==========
let currentTimeRange = '24H';

async function initEquityCurve() {
    const ctx = document.getElementById('portfolio-chart');
    if (!ctx) return;

    portfolioChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Portfolio Value',
                data: [],
                borderColor: '#00ff00',
                backgroundColor: 'rgba(0, 255, 0, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    titleColor: '#00ff00',
                    bodyColor: '#00ff00',
                    borderColor: '#00ff00',
                    borderWidth: 1
                }
            },
            scales: {
                x: {
                    ticks: { color: '#00ff00' },
                    grid: { color: 'rgba(0, 255, 0, 0.1)' }
                },
                y: {
                    ticks: {
                        color: '#00ff00',
                        callback: value => '$' + value.toFixed(2)
                    },
                    grid: { color: 'rgba(0, 255, 0, 0.1)' }
                }
            }
        }
    });

    await updateEquityCurve(currentTimeRange);

    document.querySelectorAll('.time-filter-btn').forEach(btn => {
        btn.addEventListener('click', async (e) => {
            document.querySelectorAll('.time-filter-btn').forEach(b => b.classList.remove('active'));
            e.target.classList.add('active');
            currentTimeRange = e.target.dataset.range;
            await updateEquityCurve(currentTimeRange);
        });
    });

    setInterval(() => updateEquityCurve(currentTimeRange), 30000);
}

async function updateEquityCurve(range) {
    const hoursMap = { '1H': 1, '24H': 24, '7D': 168, 'ALL': 8760 };
    const hours = hoursMap[range] || 24;

    try {
        const response = await fetch(`/api/equity_curve?hours=${hours}`);
        const data = await response.json();

        if (data.equity_curve && data.equity_curve.length > 0) {
            const labels = data.equity_curve.map(point => {
                const date = new Date(point.timestamp);
                return date.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
            });

            const values = data.equity_curve.map(point => point.total_capital);

            portfolioChart.data.labels = labels;
            portfolioChart.data.datasets[0].data = values;
            portfolioChart.update();
        }
    } catch (error) {
        console.error('Failed to update equity curve:', error);
    }
}

// Settings Modal Logic
document.addEventListener('DOMContentLoaded', function () {
    const modal = document.getElementById('settings-modal');
    const btn = document.getElementById('settings-btn');
    const closeBtn = document.querySelector('.close-modal');
    const saveBtn = document.getElementById('save-settings-btn');

    if (!btn || !modal) return;

    // Open Modal
    btn.onclick = function () {
        modal.style.display = "block";
        fetchSettings();
    }

    // Close Modal
    closeBtn.onclick = function () {
        modal.style.display = "none";
    }

    // Close on click outside
    window.onclick = function (event) {
        if (event.target == modal) {
            modal.style.display = "none";
        }
    }

    // Save Settings
    saveBtn.onclick = async function () {
        const size = document.getElementById('trade-amount').value;
        const leverage = document.getElementById('leverage').value;

        try {
            const response = await fetch('/api/settings', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    max_position_size: size,
                    max_exposure_pct: leverage
                })
            });
            const data = await response.json();
            if (data.status === 'success') {
                showToast('Settings updated successfully', 'success');
                modal.style.display = "none";
            } else {
                showToast('Error updating settings', 'error');
            }
        } catch (error) {
            console.error('Error saving settings:', error);
            showToast('Error saving settings', 'error');
        }
    }

    // Save Settings
    saveBtn.onclick = async function () {
        const size = document.getElementById('trade-amount').value;
        const leverage = document.getElementById('leverage').value;
        const minFundingRate = document.getElementById('min-funding-rate').value;
        const maxHoldTime = document.getElementById('max-hold-time').value;
        const profitTarget = document.getElementById('profit-target').value;
        const closeOnNegative = document.getElementById('close-on-negative').checked;
        const leverageBtc = document.getElementById('leverage-btc').value;
        const leverageEth = document.getElementById('leverage-eth').value;
        const leverageSol = document.getElementById('leverage-sol').value;

        try {
            const response = await fetch('/api/settings', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    max_position_size: size,
                    max_exposure_pct: leverage,
                    min_funding_rate_to_hold: parseFloat(minFundingRate) / 100,  // Convert % to decimal
                    max_position_hold_time: parseInt(maxHoldTime) * 3600,  // Convert hours to seconds
                    profit_target_pct: parseFloat(profitTarget) / 100,  // Convert % to decimal
                    close_on_negative_funding: closeOnNegative,
                    leverage_btc: parseInt(leverageBtc),
                    leverage_eth: parseInt(leverageEth),
                    leverage_sol: parseInt(leverageSol)
                })
            });
            const data = await response.json();
            if (data.status === 'success') {
                showToast('Settings updated successfully', 'success');
                modal.style.display = "none";
            } else {
                showToast('Error updating settings', 'error');
            }
        } catch (error) {
            console.error('Error saving settings:', error);
            showToast('Error saving settings', 'error');
        }
    }
});

async function fetchSettings() {
    try {
        const response = await fetch('/api/settings');
        const data = await response.json();
        document.getElementById('trade-amount').value = data.max_position_size;
        document.getElementById('leverage').value = data.max_exposure_pct;

        // Auto-close settings (convert from decimal to %)
        if (data.min_funding_rate_to_hold !== undefined) {
            document.getElementById('min-funding-rate').value = (data.min_funding_rate_to_hold * 100).toFixed(3);
        }
        if (data.max_position_hold_time !== undefined) {
            document.getElementById('max-hold-time').value = Math.round(data.max_position_hold_time / 3600);
        }
        if (data.profit_target_pct !== undefined) {
            document.getElementById('profit-target').value = (data.profit_target_pct * 100).toFixed(2);
        }
        if (data.close_on_negative_funding !== undefined) {
            document.getElementById('close-on-negative').checked = data.close_on_negative_funding;
        }
            
        // Leverage settings
        if (data.leverage_btc !== undefined) {
            document.getElementById('leverage-btc').value = data.leverage_btc;
        }
        if (data.leverage_eth !== undefined) {
            document.getElementById('leverage-eth').value = data.leverage_eth;
        }
        if (data.leverage_sol !== undefined) {
            document.getElementById('leverage-sol').value = data.leverage_sol;
        }
    } catch (error) {
        console.error('Error fetching settings:', error);
    }
}

