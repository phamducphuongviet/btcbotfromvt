# 🤖 HƯỚNG DẪN CÀI ĐẶT BOT FREQTRADE TRÊN VPS WINDOWS (24/7)

---

## 📁 CẤU TRÚC FOLDER TRÊN VPS

```
C:\FreqtradeBot\
├── freqtrade/          ← Source code Freqtrade
├── user_data/
│   ├── config.json      ← Cấu hình bot (THAY API KEYS Ở ĐÂY)
│   ├── strategies/
│   │   └── BTCAdvStrategy.py
│   └── scripts/
│       └── daily_report.py
├── venv/               ← Python virtual environment
├── requirements.txt
├── run_bot.bat         ← Script chạy bot
├── install.ps1         ← Script cài đặt tự động
└── install_service.bat ← Script cài đặt Windows Service
```

---

## 🚀 CÁC BƯỚC THỰC HIỆN

---

### BƯỚC 1: COPY FILE TỪ MÁY CHỦ (MAC/LINUX) SANG VPS

**1A. Nén folder trên máy chủ:**
```bash
zip -r freqtrade_vps.zip freqtrade_deploy/ -x "*.git*" -x "*__pycache__*"
```

**1B. Chuyển file qua VPS** (chọn 1 trong 3 cách):

| Cách | Công cụ | Hướng dẫn |
|------|---------|-----------|
| **A. WinSCP** | WinSCP | Tải tại: winscp.net → Drag & drop file zip sang VPS |
| **B. FileZilla** | FTP Client | Host: IP VPS, Port: 22, dùng SSH credentials |
| **C. SCP Terminal** | Terminal | `scp path/to/freqtrade_vps.zip user@VPS_IP:C:\FreqtradeBot` |

**1C. Giải nén trên VPS:**
```powershell
cd C:\
mkdir FreqtradeBot
cd FreqtradeBot
powershell -Command "Expand-Archive -Path .\freqtrade_vps.zip -DestinationPath ."
```

> 💡 **Kích thước sau nén: ~15MB**

---

### BƯỚC 2: CÀI ĐẶT TRÊN VPS (PowerShell Admin)

**Mở PowerShell với quyền Administrator:**
```
Win + X → Windows PowerShell (Admin)
```

**Di chuyển đến thư mục project:**
```powershell
cd C:\FreqtradeBot
```

**Chạy script cài đặt tự động:**
```powershell
.\install.ps1 -BotToken "YOUR_BOT_TOKEN" -ChatId "YOUR_CHAT_ID"
```

> ⏱️ **Thời gian cài đặt:** khoảng **15-20 phút** (tùy tốc độ internet)

> 📝 **Lấy BotToken & ChatId:** Xem chi tiết ở phần [Cấu hình Telegram](#cấu-hình-telegram)

---

### BƯỚC 3: CẬP NHẬT CONFIG.JSON

**Mở file cấu hình:**
```powershell
notepad C:\FreqtradeBot\user_data\config.json
```

**Thay thế các giá trị SAU:**

```json
"exchange": {
    "name": "binance",
    "key": "YOUR_BINANCE_API_KEY",        // ← Thay bằng API Key Binance
    "secret": "YOUR_BINANCE_API_SECRET"    // ← Thay bằng Secret Key Binance
},

"telegram": {
    "token": "YOUR_BOT_TOKEN",             // ← Thay bằng Telegram Bot Token
    "chat_id": "YOUR_CHAT_ID"              // ← Thay bằng Chat ID Telegram
},

"api_server": {
    "jwt_secret_key": "YOUR_64_CHAR_RANDOM_STRING",  // ← Tạo bằng Python
    "password": "YOUR_STRONG_PASSWORD_12_PLUS"       // ← Đổi password mạnh
},

"dry_run": true    // ← true = mô phỏng, false = tiền thật
```

**Tạo JWT Secret mới (64 ký tự ngẫu nhiên):**
```powershell
.\venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(64))"
```

---

### BƯỚC 4: TEST CHẠY BOT (DRY RUN)

**Chạy thử bot:**
```powershell
cd C:\FreqtradeBot
.\run_bot.bat
```

**Kiểm tra Telegram** — bot sẽ gửi thông báo khởi động.

**Xem logs realtime:**
```powershell
Get-Content C:\FreqtradeBot\user_data\logs\*.log -Tail 50 -Wait
```

---

### BƯỚC 5: CÀI ĐẶT WINDOWS SERVICE (CHẠY 24/7)

**Cài đặt để bot tự khởi động khi VPS restart:**
```powershell
cd C:\FreqtradeBot
.\install_service.bat
```

**Kiểm tra service:**
```powershell
# Xem trạng thái
net start

# Xem bot có chạy không
tasklist | findstr python

# Xem logs service
Get-Content C:\FreqtradeBot\user_data\logs\service_output.log -Tail 50
```

---

### BƯỚC 6: CÀI ĐẶT CRONJOB BÁO CÁO NGÀY (8:00 AM)

**Mở Task Scheduler:**
```powershell
taskschd.msc
```

**Tạo task mới:**
- **Name:** `FreqtradeDailyReport`
- **Trigger:** Daily at 8:00 AM
- **Action:** Start a program
  - **Program:** `C:\FreqtradeBot\venv\Scripts\python.exe`
  - **Arguments:** `C:\FreqtradeBot\user_data\scripts\daily_report.py`

**Hoặc dùng PowerShell:**
```powershell
$action = New-ScheduledTaskAction -Execute "C:\FreqtradeBot\venv\Scripts\python.exe" -Argument "C:\FreqtradeBot\user_data\scripts\daily_report.py"
$trigger = New-ScheduledTaskTrigger -Daily -At 8am
Register-ScheduledTask -TaskName "FreqtradeDailyReport" -Action $action -Trigger $trigger
```

---

### BƯỚC 7: TẮT CHẾ ĐỘ NGỦ/HIBERNATE

**Để bot chạy 24/7:**
```powershell
# Tắt sleep
powercfg /change standby-timeout 0

# Tắt hibernate
powercfg /change hibernate-timeout 0
```

**Hoặc vào Windows Settings:**
```
Settings → System → Power & Sleep → Set to "Never"
```

---

## 🔑 CẤU HÌNH API KEYS

### Binance API Key

1. Đăng nhập [binance.com](https://www.binance.com)
2. **Account → API Management → Create API**
3. Đặt tên: `FreqtradeBot`
4. **Bật quyền:**
   - ✅ Enable Spot & Margin Trading
   - ✅ Enable Internal Transfer
   - ❌ **KHÔNG enable Withdrawal** (bắt buộc)
5. Lưu: `API Key` và `Secret Key`

### Telegram Bot Token

1. Mở Telegram → tìm **@BotFather**
2. Gửi `/newbot`
3. Đặt tên bot → nhận **Bot Token** (VD: `123456789:ABCdef...`)

### Telegram Chat ID

1. Mở bot Telegram vừa tạo → nhấn **Start**
2. Gửi tin nhắn bất kỳ (VD: `hello`)
3. Mở link: `https://api.telegram.org/botYOUR_BOT_TOKEN/getUpdates`
4. Tìm `"id"` trong `"chat"` → đó là **Chat ID**

---

## 📱 LỆNH TELEGRAM ĐỂ THEO DÕI

| Lệnh | Mô tả |
|------|-------|
| `/status` | Trạng thái bot + lệnh đang mở |
| `/profit` | Tổng lãi/lỗ |
| `/balance` | Số dư ví |
| `/daily` | Báo cáo hôm nay |
| `/daily 7` | Báo cáo 7 ngày |
| `/daily 30` | Báo cáo 30 ngày |
| `/trades` | Lịch sử giao dịch |
| `/performance` | Hiệu suất theo cặp |
| `/stop` | Dừng bot |
| `/start` | Khởi động lại bot |
| `/help` | Tất cả commands |

---

## 📊 LỆNH QUẢN LÝ BOT TRÊN VPS

```powershell
# ===== SERVICE COMMANDS =====
net start FreqtradeBot           # Khởi động bot
net stop FreqtradeBot            # Dừng bot
sc query FreqtradeBot            # Kiểm tra trạng thái

# ===== RESTART =====
net stop FreqtradeBot && net start FreqtradeBot

# ===== LOGS =====
Get-Content C:\FreqtradeBot\user_data\logs\service_output.log -Tail 100 -Wait

# ===== XÓA SERVICE =====
C:\FreqtradeBot\nssm\nssm.exe remove FreqtradeBot confirm
```

---

## 🔧 KHẮC PHỤC SỰ CỐ

| Lỗi | Cách xử lý |
|-----|-----------|
| `Python not found` | Cài Python 3.11 thủ công: [python.org](https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe) |
| `pip install fail` | `python -m pip install --upgrade pip` |
| `TA-Lib error` | Tải wheel: [github.com/cgohlke/talib-build/releases](https://github.com/cgohlke/talib-build/releases) |
| Bot không khởi động sau restart | Kiểm tra Service: `sc query FreqtradeBot` |
| Không nhận Telegram | Kiểm tra `token` và `chat_id` trong `config.json` |
| API Binance lỗi | Kiểm tra API Key còn valid + system time chính xác |

---

## 🛡️ BẢO MẬT

### ✅ PHẢI LÀM trước khi chạy tiền thật

- [ ] **KHÔNG enable Withdrawal** cho API Key Binance
- [ ] **Bật IP restriction** trên API Key Binance (chỉ cho IP VPS)
- [ ] **Bật 2FA** trên tài khoản Binance
- [ ] **Đổi `jwt_secret_key`** (chuỗi 64 ký tự ngẫu nhiên)
- [ ] **Đổi `api_server.password`** (tối thiểu 12 ký tự)
- [ ] **Chạy dry-run 1-2 tuần** trước khi dùng tiền thật
- [ ] **Bắt đầu với $200-300** trước khi scale lên $1000

### ⚠️ CẢNH BÁO

```
🚨 Trading có rủi ro CAO — bạn có thể mất TOÀN BỘ vốn
🚨 Backtest KHÔNG đảm bảo kết quả tương lai
🚨 Thị trường crypto rất biến động — drawdown là BÌNH THƯỜNG
```

---

## ✅ CHECKLIST TRƯỚC KHI BẮT ĐẦU

- [ ] Copy file `freqtrade_vps.zip` sang VPS
- [ ] Giải nén trên VPS
- [ ] Mở PowerShell Admin
- [ ] Chạy `.\install.ps1`
- [ ] Cập nhật `config.json` (API Key, Telegram, JWT, Password)
- [ ] Test chạy bot: `.\run_bot.bat`
- [ ] Kiểm tra Telegram nhận thông báo
- [ ] Cài Windows Service: `.\install_service.bat`
- [ ] Setup cronjob báo cáo hàng ngày
- [ ] Tắt Sleep/Hibernate trong Windows Settings

---

**Version: 2.0.0**
**Updated: 2026-04-15**
