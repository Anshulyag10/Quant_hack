from typing import Dict, List
from datetime import datetime
import sys
sys.path.insert(0, '../')
from portfolio.portfolio import Portfolio
from trading.order import Order


class Reporter:
    
    @staticmethod
    def generate_portfolio_report(portfolio_summary: dict) -> str:
        report = []
        report.append("=" * 70)
        report.append(" " * 25 + "PORTFOLIO SUMMARY")
        report.append("=" * 70)
        report.append("")
        
        report.append("Overall Performance:")
        report.append(f"  Initial Capital:      ${portfolio_summary['initial_capital']:,.2f}")
        report.append(f"  Current Value:        ${portfolio_summary['portfolio_value']:,.2f}")
        report.append(f"  Cash:                 ${portfolio_summary['cash']:,.2f}")
        report.append(f"  Total Return:         {portfolio_summary['total_return']:+.2f}%")
        report.append("")
        
        report.append("Profit & Loss:")
        report.append(f"  Unrealized P&L:       ${portfolio_summary['unrealized_pnl']:+,.2f}")
        report.append(f"  Realized P&L:         ${portfolio_summary['realized_pnl']:+,.2f}")
        report.append(f"  Total P&L:            ${portfolio_summary['total_pnl']:+,.2f}")
        report.append("")
        
        report.append("Trading Activity:")
        report.append(f"  Number of Trades:     {portfolio_summary['number_of_trades']}")
        report.append(f"  Active Positions:     {portfolio_summary['active_positions']}")
        report.append(f"  Total Exposure:       ${portfolio_summary['total_exposure']:,.2f}")
        report.append("")
        
        if portfolio_summary['asset_breakdown']:
            report.append("Position Breakdown:")
            report.append("-" * 70)
            report.append(f"{'Symbol':<8} {'Qty':>10} {'Avg Price':>12} {'Current':>12} {'Unreal P&L':>14} {'Exposure':>12}")
            report.append("-" * 70)
            
            for symbol, details in portfolio_summary['asset_breakdown'].items():
                report.append(
                    f"{symbol:<8} {details['quantity']:>10.2f} "
                    f"${details['avg_price']:>11.2f} ${details['current_price']:>11.2f} "
                    f"${details['unrealized_pnl']:>13,.2f} ${details['exposure']:>11,.2f}"
                )
            report.append("-" * 70)
        
        report.append("=" * 70)
        
        return "\n".join(report)
    
    @staticmethod
    def generate_trade_log(orders: List[Order], limit: int = 20) -> str:
        report = []
        report.append("=" * 90)
        report.append(" " * 35 + "TRADE LOG")
        report.append("=" * 90)
        report.append("")
        
        if not orders:
            report.append("No trades executed yet.")
            report.append("=" * 90)
            return "\n".join(report)
        
        report.append(f"Showing last {min(limit, len(orders))} trades:")
        report.append("-" * 90)
        report.append(f"{'Order ID':<10} {'Symbol':<8} {'Side':<6} {'Quantity':>10} {'Price':>12} {'Status':<12} {'Time':<20}")
        report.append("-" * 90)
        
        for order in orders[-limit:]:
            time_str = order.filled_at.strftime('%Y-%m-%d %H:%M:%S') if order.filled_at else 'N/A'
            report.append(
                f"{order.order_id:<10} {order.symbol:<8} {order.side.value:<6} "
                f"{order.filled_quantity:>10.2f} ${order.filled_price:>11.2f} "
                f"{order.status.value:<12} {time_str:<20}"
            )
        
        report.append("-" * 90)
        report.append(f"Total trades: {len(orders)}")
        report.append("=" * 90)
        
        return "\n".join(report)
    
    @staticmethod
    def generate_risk_report(risk_metrics: dict) -> str:
        report = []
        report.append("=" * 70)
        report.append(" " * 25 + "RISK METRICS")
        report.append("=" * 70)
        report.append("")
        
        report.append("Portfolio Risk:")
        report.append(f"  Portfolio Value:          ${risk_metrics['portfolio_value']:,.2f}")
        report.append(f"  Total Exposure:           ${risk_metrics['total_exposure']:,.2f}")
        report.append(f"  Exposure Ratio:           {risk_metrics['exposure_ratio']:.2%}")
        report.append(f"  Cash Percentage:          {risk_metrics['cash_pct']:.2f}%")
        report.append("")
        
        if risk_metrics['max_position_symbol']:
            report.append("Largest Position:")
            report.append(f"  Symbol:                   {risk_metrics['max_position_symbol']}")
            report.append(f"  Exposure:                 ${risk_metrics['max_position_exposure']:,.2f}")
            report.append(f"  % of Portfolio:           {risk_metrics['max_position_pct']:.2f}%")
            report.append("")
        
        report.append("Risk Status:")
        status = "✓ Within Limits" if risk_metrics['within_exposure_limit'] else "✗ LIMIT EXCEEDED"
        report.append(f"  Exposure Limit Status:    {status}")
        report.append("")
        
        report.append("=" * 70)
        
        return "\n".join(report)
    
    @staticmethod
    def print_live_update(portfolio_summary: dict, latest_prices: Dict[str, float]):
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        print(f"\n[{timestamp}] ==================== LIVE UPDATE ====================")
        print(f"Portfolio Value: ${portfolio_summary['portfolio_value']:,.2f} | "
              f"Return: {portfolio_summary['total_return']:+.2f}% | "
              f"Unrealized P&L: ${portfolio_summary['unrealized_pnl']:+,.2f} | "
              f"Realized P&L: ${portfolio_summary['realized_pnl']:+,.2f}")
        
        if latest_prices:
            prices_str = " | ".join([f"{sym}: ${price:.2f}" for sym, price in list(latest_prices.items())[:5]])
            print(f"Prices: {prices_str}")
        
        if portfolio_summary['active_positions'] > 0:
            print(f"Active Positions: {portfolio_summary['active_positions']} | "
                  f"Total Exposure: ${portfolio_summary['total_exposure']:,.2f}")
        
        print("=" * 75)
