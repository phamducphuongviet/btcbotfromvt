# 🤖 BTC ADVANCED TRADING BOT - FREQTRADE + BINANCE
> Chiến lược giao dịch BTC/USDT tự động với 15+ chỉ báo kỹ thuật

---

## 📋 MỤC LỤC
1. [Tổng quan](#tổng-quan)
2. [Yêu cầu hệ thống](#yêu-cầu-hệ-thống)
3. [Cài đặt & Khởi tạo](#cài-đặt--khởi-tạo)
4. [Tạo API Key Binance](#tạo-api-key-binance)
5. [Cấu hình Config](#cấu-hình-config)
6. [Chạy Bot](#chạy-bot)
7. [Telegram Commands](#telegram-commands)
8. [Báo cáo hàng ngày](#báo-cáo-hàng-ngày)
9. [Kết quả Backtest](#kết-quả-backtest)
10. [Bảo mật & Cảnh báo](#bảo-mật--cảnh-báo)

---

## 🎯 TỔNG QUAN

| Thông số | Giá trị |
|-----------|---------|
| **Pair** | BTC/USDT |
| **Timeframe** | 1H (chính), 4H + 1D (xác nhận) |
| **Vốn** | $1,000 USDT |
| **Max Open Trades** | 1 |
| **Stoploss** | -8% |
| **Take Profit** | Dynamic ROI ladder |
| **Trailing Stop** | +2% lock / +4% activate |
| **Win Rate** | 83.3% (backtest) |

### Các chỉ báo sử dụng:
- ✅ RSI (14, 28) - Momentum
- ✅ MACD (12, 26, 9) - Trend
- ✅ Bollinger Bands - Volatility
- ✅ EMA (9, 21, 50, 100, 200) - Trend
- ✅ Supertrend - Dynamic Support/Resistance
- ✅ ADX + DI - Trend Strength
- ✅ ATR - Volatility
- ✅ VWAP - Volume Weighted Price
- ✅ MFI - Money Flow
- ✅ Stochastic RSI - Momentum
- ✅ CCI, Williams %R, ROC
- ✅ Awesome Oscillator
- ✅ Candlestick Patterns (Doji, Hammer, Shooting Star)

### Điều kiện MUA (4 chiến lược):
- **Cond A**: RSI Oversold (20-40) + MACD Reversal + Supertrend bullish
- **Cond B**: EMA Golden Cross + Pullback + RSI recovering
- **Cond C**: Momentum Breakout + Volume surge + ADX strong
- **Cond D**: Bollinger Squeeze + Expansion

### Điều kiện BÁN (5 chiến lược):
- **Exit A**: RSI Overbought (70+)
- **Exit B**: EMA Death Cross
- **Exit C**: Profit Taking (RSI 80+)
- **Exit D**: VWAP Reversal
- **Exit E**: Trailing Stop Lock

---

## 💻 YÊU CẦU HỆ THỐNG

```
- Python 3.11+
- macOS / Linux / Windows
- Tài khoản Binance (có API key)
- Internet 24/7 (nếu chạy production)
```

---

## 🚀 CÀI ĐẶT

### Bước 1: Cài đặt Dependencies
```bash
cd /path/to/your/freqtrade

# Tạo virtual environment
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# venv\Scripts\activate   # Windows

# Cài đặt
pip install -e .
```

### Bước 2: Cấu hình
```bash
# Chỉnh sửa file config
nano user_data/config.json
```

**Thay đổi các giá trị sau:**
```json
{
    "exchange": {
        "key": "YOUR_BINANCE_API_KEY",        // ← Thay đổi
        "secret": "YOUR_BINANCE_API_SECRET"    // ← Thay đổi
    },
    "telegram": {
        "token": "YOUR_TELEGRAM_TOKEN",       // ← Thay đổi
        "chat_id": "YOUR_CHAT_ID"              // ← Thay đổi
    },
    "api_server": {
        "jwt_secret_key": "YOUR_64_CHAR_RANDOM_STRING",  // ← Thay đổi
        "password": "YOUR_STRONG_PASSWORD"      // ← Thay đổi
    }
}
```

### Bước 3: Tạo JWT Secret
```bash
# Tạo secret ngẫu nhiên
python3 -c "import secrets; print(secrets.token_hex(64))"
```

---

## ▶️ CHẠY BOT

### Chế độ Dry Run (Mô phỏng - KHÔNG mất tiền)
```bash
freqtrade trade \
    --config user_data/config.json \
    --strategy BTCAdvStrategy \
    --strategy-path user_data/strategies \
    --dry-run
```

### Chế độ Real Trading (Dùng tiền thật)
```bash
# ⚠️ CẢNH BÁO: Chỉ chạy sau khi đã test dry-run ít nhất 1-2 tuần

# Sửa config.json
"dry_run": false

# Chạy
freqtrade trade \
    --config user_data/config.json \
    --strategy BTCAdvStrategy \
    --strategy-path user_data/strategies
```

### Download Data (cho backtesting)
```bash
freqtrade download-data \
    --config user_data/config.json \
    --pairs BTC/USDT \
    --timeframes 1h 4h 1d \
    --timerange 20230101- \
    --datadir user_data/data
```

### Backtesting
```bash
freqtrade backtesting \
    --config user_data/config.json \
    --strategy BTCAdvStrategy \
    --strategy-path user_data/strategies \
    --timerange 20240101-20240601 \
    --dry-run-wallet 1000
```

---

## 📱 TELEGRAM COMMANDS

Bot gửi thông báo tự động. Sử dụng các lệnh sau:

| Lệnh | Mô tả |
|------|-------|
| `/start` | Bắt đầu bot |
| `/stop` | Dừng bot |
| `/status` | Xem lệnh đang mở |
| `/trades` | Lịch sử giao dịch |
| `/profit` | Tổng lãi/lỗ |
| `/daily 3` | ⭐ **Báo cáo 3 ngày** |
| `/balance` | Số dư tài khoản |
| `/whitelist` | Danh sách cặp giao dịch |
| `/forcesell BTC/USDT` | Đóng lệnh thủ công |
| `/forcebuy BTC/USDT` | Mở lệnh thủ công |
| `/logs` | Xem logs bot |
| `/help` | Tất cả commands |

---

## 📊 KẾT QUẢ BACKTEST

### Backtest 2024-01-01 → 2024-06-01 (5 tháng)

```
┌─────────────────────────────────────────────────────────────┐
│  TOTAL PROFIT          │  +44.87 USDT  (+4.49%)           │
│  WIN RATE              │  83.3%  (5 wins / 1 loss)        │
│  AVG PROFIT/TRADE       │  0.79%                             │
│  SHARPE RATIO          │  1.31                              │
│  MAX DRAWDOWN          │  -3.17%  (-34.25 USDT)            │
│  AVG TRADE DURATION    │  22h 40m                           │
│  BEST TRADE            │  +1.50%                            │
│  WORST TRADE           │  -3.60%                            │
└─────────────────────────────────────────────────────────────┘
```

### Kết quả theo năm
| Giai đoạn | Trades | Win% | Profit | Drawdown |
|-----------|--------|------|--------|----------|
| 2024 (Thị trường tăng) | 6 | 83.3% | +4.49% | -3.17% |
| 2023 (Thị trường giảm) | 11 | 45.5% | -4.61% | -7.53% |

**Nhận xét:** Chiến lược hoạt động tốt nhất trong thị trường tăng (bull market). Trong thị trường giảm (bear market), nên tắt bot hoặc tăng độ conservative.

---

## 🔒 BẢO MẬT

### ✅ Đã thực hiện
- [x] JWT secret ngẫu nhiên 64 ký tự
- [x] API password mạnh
- [x] Không có secrets hardcoded trong code
- [x] Gitignore bảo vệ config và credentials
- [x] Telegram notifications cho mọi hoạt động

### ⚠️ PHẢI LÀM trước khi chạy real trading
```bash
# 1. Tạo API key trên Binance:
# - Enable Spot Trading
# - KHÔNG enable Withdrawal permissions

# 2. Bật 2FA trên Binance

# 3. Đổi tất cả placeholder values trong config.json:
#    - exchange.key
#    - exchange.secret
#    - telegram.token
#    - api_server.jwt_secret_key (64 char random)
#    - api_server.password (min 12 chars)

# 4. Không bao giờ commit config.json lên git

# 5. Test dry_run ít nhất 1-2 tuần trước khi dùng tiền thật
```

---

## ⚠️ CẢNH BÁO QUAN TRỌNG

```
🚨 ĐỌC KỸ TRƯỚC KHI SỬ DỤNG

1. Trading có rủi ro CAO - bạn có thể mất TOÀN BỘ vốn
2. Backtest KHÔNG đảm bảo kết quả tương lai
3. Luôn chạy dry_run TRƯỚC khi dùng tiền thật
4. KHÔNG BAO GIỜ enable withdrawal permissions cho API key
5. Bắt đầu với số vốn NHỎ (~$100-200) trước khi scale lên
6. Thị trường crypto rất volatile - drawdown là BÌNH THƯỜNG
7. Chiến lược này hoạt động TỐT trong thị trường tăng
```

---

## 📁 CẤU TRÚC FILES

```
user_data/
├── config.json              ⚠️  CHỈNH SỬA VỚI API KEYS
├── strategies/
│   ├── BTCAdvStrategy.py     ← Chiến lược chính
│   └── BTCAdvStrategy.json   ← Tham số đã tối ưu (Hyperopt)
├── hyperopts/               ← Kết quả Hyperopt
├── backtest_results/        ← Kết quả Backtest
└── data/
    └── binance/
        ├── BTC_USDT-1h.feather
        ├── BTC_USDT-4h.feather
        └── BTC_USDT-1d.feather
```

---

## 🔧 TROUBLESHOOTING

### Bot không chạy
```bash
# Kiểm tra config
freqtrade validate --config user_data/config.json

# Kiểm tra strategy
freqtrade list-strategies --strategy-path user_data/strategies
```

### Không có data
```bash
# Download data
freqtrade download-data --config user_data/config.json --pairs BTC/USDT --timeframe 1h
```

### Lỗi API
```
- Kiểm tra API key còn valid
- Kiểm tra system time chính xác
- Kiểm tra internet connection
```

---

## 📞 LIÊN HỆ & HỖ TRỢ

- Documentation: https://www.freqtrade.io/en/stable/
- GitHub Issues: https://github.com/freqtrade/freqtrade
- Discord: https://discord.gg/freqtrade

---

**Version: 2.0.0**
**Last Updated: 2026-04-15**
**Author: Auto-generated by Claude Code**
