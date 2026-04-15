#!/usr/bin/env python3
"""
Freqtrade Daily Report Generator
Gửi báo cáo tổng kết giao dịch hàng ngày qua Telegram
Chạy mỗi ngày lúc 08:00 AM qua cronjob
"""

import json
import sqlite3
import requests
from datetime import datetime, timedelta
import os

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "tradesv3.sqlite")
TELEGRAM_API = "https://api.telegram.org/bot{TOKEN}/sendMessage"


def load_config():
    with open(CONFIG_PATH, "r") as f:
        return json.load(f)


def get_trade_summary(days=1):
    """Lấy tổng kết giao dịch trong N ngày gần nhất."""
    db_file = os.path.join(os.path.dirname(__file__), "..", "..", "tradesv3.sqlite")
    if not os.path.exists(db_file):
        return None

    since = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")

    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            COUNT(*) as total_trades,
            SUM(CASE WHEN closed_profit > 0 THEN 1 ELSE 0 END) as wins,
            SUM(CASE WHEN closed_profit <= 0 THEN 1 ELSE 0 END) as losses,
            SUM(closed_profit) as total_profit,
            SUM(closed_profit_abs) as total_profit_usdt,
            MAX(closed_profit) as best_trade,
            MIN(closed_profit) as worst_trade,
            AVG(closed_profit) as avg_profit
        FROM trades
        WHERE timestamp >= ?
    """, (since,))

    row = cursor.fetchone()
    conn.close()

    if row and row[0] and row[0] > 0:
        return {
            "total_trades": row[0],
            "wins": row[1] or 0,
            "losses": row[2] or 0,
            "total_profit_pct": row[3] or 0,
            "total_profit_usdt": row[4] or 0,
            "best_trade": row[5] or 0,
            "worst_trade": row[6] or 0,
            "avg_profit": row[7] or 0,
            "win_rate": round((row[1] or 0) / row[0] * 100, 1) if row[0] else 0,
        }
    return None


def send_telegram_message(token: str, chat_id: str, text: str):
    """Gửi thông báo qua Telegram Bot."""
    url = TELEGRAM_API.format(TOKEN=token)
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}
    try:
        r = requests.post(url, json=payload, timeout=10)
        return r.status_code == 200
    except Exception as e:
        print(f"Telegram error: {e}")
        return False


def generate_report(days=1):
    """Tạo báo cáo dạng Markdown."""
    summary = get_trade_summary(days)
    if not summary:
        return "📊 *Freqtrade Daily Report*\n\n❌ Không có giao dịch nào trong kỳ này."

    win_emoji = "🟢" if summary["total_profit_usdt"] >= 0 else "🔴"
    best_emoji = "📈" if summary["best_trade"] >= 0 else "📉"

    report = f"""
📊 *Freqtrade Daily Report*
📅 {datetime.now().strftime('%d/%m/%Y - %H:%M')}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📈 *TỔNG KẾT GIAO DỊCH*
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔢 Tổng lệnh: *{summary['total_trades']}*
✅ Thắng: *{summary['wins']}* | ❌ Thua: *{summary['losses']}*
📊 Tỷ lệ thắng: *{summary['win_rate']}%*

{win_emoji} *Lợi nhuận: {summary['total_profit_usdt']:+.2f} USDT*
   ({summary['total_profit_pct']:+.2f}%)

{best_emoji} Best Trade: *{summary['best_trade']:+.2f}%*
   Worst Trade: *{summary['worst_trade']:+.2f}%*
   Avg Trade: *{summary['avg_profit']:+.2f}%*

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚙️ Cài đặt: BTC/USDT · 1H · $1000
🤖 BTCAdvStrategy v2.0
"""
    return report


if __name__ == "__main__":
    config = load_config()
    telegram = config.get("telegram", {})

    report = generate_report(days=1)

    if telegram.get("enabled"):
        token = telegram.get("token", "")
        chat_id = telegram.get("chat_id", "")
        if token and chat_id and token != "YOUR_TELEGRAM_BOT_TOKEN_REPLACE_ME":
            send_telegram_message(token, chat_id, report)
            print("✅ Report sent to Telegram")
        else:
            print("⚠️ Telegram chưa được cấu hình")
            print(report)
    else:
        print(report)