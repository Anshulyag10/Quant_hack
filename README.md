# QuantQuest - Python-Based Simulated Trading Platform

A fully self-contained trading simulation system that demonstrates algorithmic trading, data handling, and performance tracking.

## 🎯 Features

### ✅ Core Requirements

1. **Market Data Generation**
   - Synthetic price data generator using Geometric Brownian Motion (random walk)
   - Realistic market behavior simulation with volatility and drift
   - Support for both streaming and batch data feeding
   - OHLCV (Open, High, Low, Close, Volume) data generation

2. **Trading Engine**
   - Strategy execution engine with multiple built-in strategies:
     - Moving Average Crossover
     - Momentum Strategy
     - Mean Reversion Strategy
   - Market, Limit, and Stop order types
   - Real-time order execution and fill simulation
   - Order status tracking

3. **Portfolio & Risk Tracking**
   - **Unrealized P&L**: Profit/loss of open positions
   - **Realized P&L**: Profit/loss from closed trades
   - **Portfolio Exposure**: Per asset and total exposure tracking
   - Position tracking with average price calculation
   - Comprehensive risk metrics and limits

4. **Additional Features**
   - Real-time visualization with matplotlib
   - Comprehensive reporting system
   - CLI interface with multiple configuration options
   - Both batch and streaming execution modes
   - Risk management with position limits

## 📁 Project Structure

```
quantquest/
├── src/
│   ├── __init__.py
│   ├── market_data/
│   │   ├── __init__.py
│   │   ├── generator.py      # Market data generation
│   │   └── stream.py          # Data streaming
│   ├── trading/
│   │   ├── __init__.py
│   │   ├── order.py           # Order management
│   │   ├── strategies.py      # Trading strategies
│   │   └── engine.py          # Trading engine
│   ├── portfolio/
│   │   ├── __init__.py
│   │   ├── portfolio.py       # Portfolio tracking
│   │   └── risk_manager.py    # Risk management
│   └── reporting/
│       ├── __init__.py
│       ├── visualizer.py      # Charts and plots
│       └── reporter.py        # Text reports
├── main.py                    # Main application
├── requirements.txt           # Dependencies
└── README.md                  # This file
```

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup Steps

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Anshulyag10/Quant_hack.git
   cd Quant_hack
   ```

2. **Create a virtual environment (optional but recommended):**
   ```bash
   python -m venv .venv
   
   # On Windows:
   .venv\Scripts\activate
   
   # On macOS/Linux:
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## 📖 Usage

### Basic Usage

Run with default settings (Moving Average Crossover strategy, batch mode):
```bash
python main.py
```

### Command-Line Options

```bash
python main.py [OPTIONS]

Options:
  --symbols SYMBOL [SYMBOL ...]
                        Trading symbols (default: AAPL GOOGL MSFT)
  --strategy {ma_crossover,momentum,mean_reversion}
                        Trading strategy (default: ma_crossover)
  --capital CAPITAL     Initial capital (default: 100000)
  --mode {batch,stream}
                        Execution mode (default: batch)
  --steps STEPS         Number of steps for batch mode (default: 500)
  --duration DURATION   Number of ticks for stream mode (default: 100)
  --interval INTERVAL   Seconds between ticks in stream mode (default: 0.5)
```

### Examples

**1. Run with different symbols:**
```bash
python main.py --symbols TSLA AMZN NFLX
```

**2. Use Momentum strategy:**
```bash
python main.py --strategy momentum --capital 50000
```

**3. Run in streaming mode:**
```bash
python main.py --mode stream --duration 200 --interval 1.0
```

**4. Full custom configuration:**
```bash
python main.py --symbols BTC ETH --strategy mean_reversion --capital 250000 --mode batch --steps 1000
```

## 📊 Output

The platform generates:

1. **Console Reports:**
   - Portfolio Summary (capital, returns, P&L)
   - Trade Log (recent trades)
   - Risk Metrics (exposure, limits)
   - Live updates (in streaming mode)

2. **Visualizations (PNG files):**
   - `portfolio_value.png` - Portfolio value over time
   - `pnl_report.png` - Unrealized and realized P&L
   - `<SYMBOL>_price_history.png` - Price charts for each symbol
   - `portfolio_exposure.png` - Exposure by asset

## 🧠 Trading Strategies

### 1. Moving Average Crossover
- **Logic**: Buy when short MA crosses above long MA, sell when it crosses below
- **Parameters**: 
  - Short window: 10 periods
  - Long window: 30 periods
- **Best for**: Trending markets

### 2. Momentum Strategy
- **Logic**: Buy on strong upward momentum, sell on strong downward momentum
- **Parameters**:
  - Lookback period: 20 periods
  - Threshold: 2% price change
- **Best for**: Volatile markets with clear trends

### 3. Mean Reversion
- **Logic**: Buy when price is oversold (below lower Bollinger Band), sell when overbought
- **Parameters**:
  - Window: 20 periods
  - Standard deviations: 2.0
- **Best for**: Range-bound markets

## 🎓 Key Concepts

### Market Data Generation
- Uses **Geometric Brownian Motion** to simulate realistic price movements
- Configurable volatility and drift parameters
- Generates OHLCV data with random volume

### Order Execution
- **Market Orders**: Filled immediately at current price
- **Limit Orders**: Filled when price reaches limit
- **Stop Orders**: Triggered when price reaches stop level

### Portfolio Tracking
- **Unrealized P&L**: `(current_price - avg_price) × quantity`
- **Realized P&L**: Cumulative profit from closed positions
- **Exposure**: `|quantity × current_price|`

### Risk Management
- Position size limits (default: 20% of portfolio)
- Total exposure limits (default: 150% of portfolio value)
- Stop loss and take profit levels

## 🔧 Customization

### Adding a New Strategy

1. Create a new strategy class in `src/trading/strategies.py`:
```python
class MyStrategy(TradingStrategy):
    def __init__(self, param1, param2):
        super().__init__("My Strategy")
        self.param1 = param1
        self.param2 = param2
        self.positions = {}
    
    def generate_signals(self, symbol, market_data):
        orders = []
        # Your strategy logic here
        return orders
```

2. Register it in `main.py`:
```python
elif strategy_type == 'my_strategy':
    self.strategy = MyStrategy(param1=value1, param2=value2)
```

### Modifying Market Data
Adjust parameters in `MarketDataGenerator`:
- `volatility`: Market volatility (default: 0.01-0.03)
- `drift`: Price drift/trend (default: -0.0005 to 0.0005)
- `initial_prices`: Starting prices for symbols

## 📈 Performance Metrics

The platform tracks:
- Total Return %
- Unrealized P&L
- Realized P&L
- Win Rate
- Number of Trades
- Maximum Drawdown
- Sharpe Ratio (can be added)

## 🐛 Troubleshooting

**Issue**: `ModuleNotFoundError`
- **Solution**: Ensure you're in the project directory and dependencies are installed

**Issue**: No plots displayed
- **Solution**: Plots are saved as PNG files in the current directory

**Issue**: Strategy not generating trades
- **Solution**: Increase the number of steps or check strategy parameters

## 📝 License

MIT License - Feel free to use and modify for your projects!

## 👥 Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues.

## 🎉 Acknowledgments

- Built for algorithmic trading education and simulation
- Uses industry-standard libraries (NumPy, Pandas, Matplotlib)
- Implements realistic market simulation and order execution

---

**Happy Trading! 🚀📈**

For questions or support, please open an issue on GitHub.
