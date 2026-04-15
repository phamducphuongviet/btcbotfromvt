# 🤖 BTC Advanced Trading Bot — Freqtrade

> Chiến lược giao dịch BTC/USDT tự động trên Binance, sử dụng **Freqtrade** với 15+ chỉ báo kỹ thuật, tối ưu bằng Hyperopt.

---

## 📋 Mục lục

- [Tổng quan](#tổng-quan)
- [Tính năng](#tính-năng)
- [Yêu cầu hệ thống](#yêu-cầu-hệ-thống)
- [Cài đặt nhanh](#cài-đặt-nhanh)
- [Cấu hình](#cấu-hình)
- [Chạy Bot](#chạy-bot)
- [VPS Windows 24/7](#vps-windows-247)
- [Chiến lược giao dịch](#chiến-lược-giao-dịch)
- [Kết quả Backtest](#kết-quả-backtest)
- [Bảo mật](#bảo-mật)
- [Cảnh báo](#cảnh-báo)

---

## 🎯 Tổng quan

| Thông số | Giá trị |
|-----------|---------|
| **Cặp giao dịch** | BTC/USDT |
| **Timeframe chính** | 1H (xác nhận 4H + 1D) |
| **Vốn khuyến nghị** | $1,000 USDT |
| **Số lệnh tối đa** | 1 lệnh/lúc |
| **Stoploss** | -4.1% |
| **Take Profit** | Dynamic ROI ladder |
| **Trailing Stop** | +32.7% lock / +39.9% activate |
| **Sàn** | Binance |

---

## ✨ Tính năng

### Chỉ báo kỹ thuật (15+)

- **Momentum:** RSI (14, 28), Stochastic RSI, MFI, Williams %R, ROC, CCI
- **Trend:** MACD, EMA (9/21/50/100/200), ADX + DI, Supertrend, AO
- **Volatility:** Bollinger Bands, ATR, Keltner Channel, Donchian Channel
- **Volume:** VWAP, OBV, Volume Ratio, Chaikin Money Flow
- **Pattern:** Doji, Hammer, Shooting Star recognition

### Chiến lược giao dịch

**4 Điều kiện MUA:**

- **Cond A:** RSI Oversold (20-40) + MACD Reversal + Supertrend bullish
- **Cond B:** EMA Golden Cross + Pullback + RSI recovering
- **Cond C:** Momentum Breakout + Volume surge + ADX strong
- **Cond D:** Bollinger Squeeze + Expansion

**5 Điều kiện BÁN:**

- **Exit A:** RSI Overbought (70+) + Supertrend bearish
- **Exit B:** EMA Death Cross
- **Exit C:** Profit Taking (RSI 80+)
- **Exit D:** VWAP Reversal
- **Exit E:** Trailing Stop Lock

### Bảo vệ giao dịch

- Cooldown Period (4 candles giữa các lệnh)
- Stoploss Guard (3 stoploss trong 60 phút)
- Xác nhận đa khung thời gian (4H + 1D)
- Kiểm tra biến động trước entry
- Kiểm tra downtrend trên daily chart

---

## 💻 Yêu cầu hệ thống

```
- Python 3.11+
- macOS / Linux / Windows VPS
- Tài khoản Binance (có API key)
- Kết nối internet 24/7 (nếu chạy production)
```

---

## 🚀 Cài đặt nhanh

### macOS / Linux

```bash
# Clone hoặc giải nén project
cd /path/to/BTCbotfromvt

# Tạo virtual environment
python3 -m venv venv
source venv/bin/activate

# Cài đặt dependencies
pip install -e .

# Tải dữ liệu lịch sử
freqtrade download-data \
  --config user_data/config.json \
  --pairs BTC/USDT \
  --timeframes 1h 4h 1d \
  --timerange 20230101-
```

### Windows VPS

```powershell
# Mở PowerShell Admin
cd C:\FreqtradeBot

# Chạy script cài đặt tự động
.\install.ps1
```

Xem chi tiết: [freqtrade_deploy/VPS_SETUP_GUIDE.md](freqtrade_deploy/VPS_SETUP_GUIDE.md)

---

## ⚙️ Cấu hình

### 1. Tạo Binance API Key

1. Đăng nhập [binance.com](https://www.binance.com)
2. **Account → API Management → Create API**
3. Đặt tên: `FreqtradeBot`
4. **Bật quyền:**
   - Enable Spot & Margin Trading
   - Enable Internal Transfer
   - **KHÔNG enable Withdrawal** (bắt buộc)

### 2. Tạo Telegram Bot (tuỳ chọn)

1. Mở Telegram → tìm **@BotFather**
2. Gửi `/newbot` → đặt tên → nhận **Bot Token**
3. Gửi tin nhắn cho bot → lấy **Chat ID** từ:
   ```
   https://api.telegram.org/botYOUR_TOKEN/getUpdates
   ```

### 3. Cập nhật `config.json`

```json
"exchange": {
    "name": "binance",
    "key": "YOUR_BINANCE_API_KEY",
    "secret": "YOUR_BINANCE_API_SECRET"
},

"telegram": {
    "token": "YOUR_BOT_TOKEN",
    "chat_id": "YOUR_CHAT_ID"
},

"api_server": {
    "jwt_secret_key": "YOUR_64_CHAR_RANDOM_STRING",
    "password": "YOUR_STRONG_PASSWORD"
}
```

**Tạo JWT Secret:**

```bash
python3 -c "import secrets; print(secrets.token_hex(64))"
```

---

## ▶️ Chạy Bot

### Chế độ Dry Run (Mô phỏng — Không mất tiền)

```bash
freqtrade trade \
    --config user_data/config.json \
    --strategy BTCAdvStrategy \
    --strategy-path user_data/strategies \
    --dry-run
```

### Chế độ Real Trading (Tiền thật)

```bash
# CHỈ SAU KHI test dry-run 1-2 tuần
freqtrade trade \
    --config user_data/config.json \
    --strategy BTCAdvStrategy \
    --strategy-path user_data/strategies
```

---

## 🖥️ VPS Windows 24/7

### Auto-restart khi VPS restart

```powershell
.\install_service.bat
```

### Quản lý Service

```powershell
net start FreqtradeBot     # Khởi động
net stop FreqtradeBot      # Dừng
sc query FreqtradeBot      # Kiểm tra trạng thái
```

Xem chi tiết: [freqtrade_deploy/VPS_SETUP_GUIDE.md](freqtrade_deploy/VPS_SETUP_GUIDE.md)

---

## 📊 Chiến lược giao dịch

### Multi-Timeframe Analysis

```
Daily (1D)  → Xác nhận xu hướng dài hạn (EMA200)
4H          → Xác nhận xu hướng trung hạn
1H          → Khung thời gian chính — Tín hiệu MUA/BÁN
```

### Entry Signal Logic

Bot chỉ vào lệnh khi **tất cả** điều kiện của 1 trong 4 chiến lược được thỏa mãn:

- RSI trong vùng phù hợp (20-65 tùy chiến lược)
- MACD histogram dương (xác nhận momentum)
- EMA alignment (trend direction)
- Supertrend bullish
- Volume xác nhận (volume_ratio > 1.0)
- Price > VWAP
- Xác nhận từ Daily chart

### Risk Management

- **Position Size:** 99% balance (1 lệnh duy nhất)
- **Hard Stoploss:** -4.1% (tự động cắt lỗ)
- **Trailing Stop:** Lock +32.7% profit → theo dõi đến +39.9%
- **ROI Ladder:** Exit sớm nếu chưa có trend mạnh

---

## 📈 Kết quả Backtest

### Backtest: 2024-01-01 → 2026-04-15 (28 tháng)

| Metric | Giá trị |
|--------|---------|
| **Total Profit** | +5.18 USDT (+0.52%) |
| **Win Rate** | 50.0% (28 wins / 28 losses) |
| **Best Trade** | +3.50% |
| **Worst Trade** | -4.29% |
| **Max Drawdown** | -10.04% |
| **Avg Duration** | 18h 46m |
| **Total Trades** | 56 |

> **Lưu ý:** Kết quả backtest **không đảm bảo** kết quả tương lai. Chiến lược này hoạt động tốt trong thị trường tăng (bull market).

---

## 🛡️ Bảo mật

### PHẢI LÀM trước khi chạy tiền thật

- **KHÔNG BAO GIỜ** enable Withdrawal cho API key
- Bật **IP restriction** (chỉ cho IP VPS)
- Bật **2FA** trên tài khoản Binance
- Đổi `jwt_secret_key` (chuỗi 64 ký tự ngẫu nhiên)
- Đổi `api_server.password` (tối thiểu 12 ký tự)
- **Không bao giờ commit** `config.json` với API keys lên git

### File bảo mật (.gitignore đã được cấu hình)

```
user_data/config.json        ← Chứa API keys (KHÔNG commit)
user_data/*.sqlite           ← Database giao dịch
user_data/logs/              ← Log files
venv/                        ← Virtual environment
```

---

## ⚠️ Cảnh báo

> Trading có rủi ro CAO — bạn có thể mất TOÀN BỘ vốn
> Backtest KHÔNG đảm bảo kết quả tương lai
> Luôn chạy dry-run ÍT NHẤT 1-2 tuần trước khi dùng tiền thật
> Bắt đầu với $200-300 trước khi scale lên $1000
> Thị trường crypto rất biến động — drawdown là BÌNH THƯỜNG

---

## 📁 Cấu trúc dự án

```
BTCbotfromvt/
├── freqtrade/                    ← Source code Freqtrade
├── user_data/
│   ├── config.json               ← CẤU HÌNH BOT (thay keys ở đây)
│   ├── strategies/
│   │   ├── BTCAdvStrategy.py     ← Chiến lược chính
│   │   └── BTCAdvStrategy.json   ← Hyperopt parameters
│   ├── scripts/
│   │   └── daily_report.py       ← Script báo cáo hàng ngày
│   └── data/                     ← Dữ liệu lịch sử BTC
├── freqtrade_deploy/
│   ├── install.ps1               ← Script cài đặt VPS (PowerShell)
│   ├── install_service.bat       ← Script cài Windows Service
│   ├── run_bot.bat               ← Script chạy bot
│   └── VPS_SETUP_GUIDE.md        ← Hướng dẫn chi tiết VPS
├── requirements.txt
├── pyproject.toml
└── README.md
```

---

## 📱 Telegram Commands

| Lệnh | Mô tả |
|------|-------|
| `/status` | Xem lệnh đang mở |
| `/profit` | Tổng lãi/lỗ |
| `/balance` | Số dư ví |
| `/daily` | Báo cáo hôm nay |
| `/daily 7` | Báo cáo 7 ngày |
| `/trades` | Lịch sử giao dịch |
| `/performance` | Hiệu suất theo cặp |
| `/stop` | Dừng bot |
| `/start` | Khởi động lại bot |

---

## 🔧 Các lệnh hữu ích

```bash
# Download dữ liệu
freqtrade download-data --config user_data/config.json \
  --pairs BTC/USDT --timeframes 1h 4h 1d --timerange 20230101-

# Backtest
freqtrade backtesting --config user_data/config.json \
  --strategy BTCAdvStrategy --timerange 20240101-20260415

# Tối ưu Hyperopt
freqtrade hyperopt --config user_data/config.json \
  --strategy BTCAdvStrategy --epochs 500 \
  --timerange 20240101-20251201

# Xem logs
tail -f user_data/logs/freqtrade.log
```

---

## 📚 Tài liệu tham khảo

- [Freqtrade Documentation](https://www.freqtrade.io/en/stable/)
- [Freqtrade GitHub](https://github.com/freqtrade/freqtrade)
- [Freqtrade Discord](https://discord.gg/freqtrade)

---

**⚠️ Disclaimer:** Dự án này chỉ mang tính chất **giáo dục và nghiên cứu**. Tác giả không chịu trách nhiệm cho bất kỳ khoản lỗ nào phát sinh từ việc sử dụng bot này. Hãy giao dịch có trách nhiệm.

**Version:** 2.0.0
**Updated:** 2026-04-15