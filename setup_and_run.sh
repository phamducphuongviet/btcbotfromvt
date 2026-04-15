#!/bin/bash
# ============================================================
# FREQTRADE BTC TRADING BOT - SETUP & RUN SCRIPT
# ============================================================
# Version: 2.0
# Author: Auto-generated
# Description: Complete setup and management script
# ============================================================

set -e

# Colors for terminal output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color
BOLD='\033[1m'

# Project paths
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
USER_DATA="$PROJECT_DIR/user_data"
CONFIG="$USER_DATA/config.json"
STRATEGY_DIR="$USER_DATA/strategies"
VENV_DIR="$PROJECT_DIR/venv"

# ============================================================
# HELPER FUNCTIONS
# ============================================================

log_info()  { echo -e "${BLUE}[INFO]${NC} $1"; }
log_ok()    { echo -e "${GREEN}[OK]${NC} $1"; }
log_warn()  { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }
log_step()  { echo -e "\n${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"; echo -e "${CYAN}▶ $1${NC}"; echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"; }

# ============================================================
# STEP 0: CHECK PREREQUISITES
# ============================================================

check_requirements() {
    log_step "STEP 0: Checking Prerequisites"

    # Check Python version
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
        log_info "Python version: $PYTHON_VERSION"
        if [[ $(echo "$PYTHON_VERSION < 3.11" | bc -l 2>/dev/null || echo "0") == "1" ]]; then
            log_warn "Python 3.11+ recommended. Current: $PYTHON_VERSION"
        fi
    else
        log_error "Python 3 not found. Please install Python 3.11+"
        exit 1
    fi

    # Check pip
    if ! command -v pip3 &> /dev/null; then
        log_error "pip3 not found"
        exit 1
    fi

    # Check OS
    OS="$(uname -s)"
    log_info "Operating System: $OS"

    log_ok "All prerequisites checked"
}

# ============================================================
# STEP 1: SETUP VIRTUAL ENVIRONMENT
# ============================================================

setup_venv() {
    log_step "STEP 1: Setting Up Virtual Environment"

    if [ -d "$VENV_DIR" ]; then
        log_warn "Virtual environment already exists at $VENV_DIR"
        read -p "Recreate? (y/N): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            log_info "Removing old venv..."
            rm -rf "$VENV_DIR"
        else
            log_info "Using existing venv"
            return 0
        fi
    fi

    log_info "Creating virtual environment..."
    python3 -m venv "$VENV_DIR"

    if [ "$OS" == "Darwin" ]; then
        source "$VENV_DIR/bin/activate"
    else
        source "$VENV_DIR/bin/activate"
    fi

    log_info "Upgrading pip..."
    pip3 install --upgrade pip

    log_ok "Virtual environment ready"
}

# ============================================================
# STEP 2: INSTALL DEPENDENCIES
# ============================================================

install_deps() {
    log_step "STEP 2: Installing Dependencies"

    # Check if in venv
    if [ -z "$VIRTUAL_ENV" ]; then
        log_info "Activating venv..."
        source "$VENV_DIR/bin/activate"
    fi

    log_info "Installing freqtrade..."
    pip3 install freqtrade

    # Install TA-Lib (optional but recommended)
    log_info "Installing TA-Lib wrapper..."
    pip3 install ta-lib || log_warn "TA-Lib installation failed. Using fallback."

    log_ok "Dependencies installed"
}

# ============================================================
# STEP 3: GENERATE SECURE SECRETS
# ============================================================

generate_secrets() {
    log_step "STEP 3: Generating Secure Secrets"

    if [ -f "$CONFIG" ]; then
        # Check if already configured
        if grep -q "YOUR_BINANCE_API_KEY_REPLACE_ME" "$CONFIG"; then
            log_warn "Config still has placeholder values!"
            log_info "Please edit $CONFIG and fill in your credentials"
            echo
            echo "Required settings:"
            echo "  1. exchange.key         → Your Binance API Key"
            echo "  2. exchange.secret      → Your Binance API Secret"
            echo "  3. telegram.token       → Your Telegram Bot Token"
            echo "  4. telegram.chat_id     → Your Telegram Chat ID"
            echo "  5. api_server.jwt_secret_key → Generate with: python3 -c \"import secrets; print(secrets.token_hex(64))\""
            echo "  6. api_server.password  → Strong password (min 12 chars)"
            echo
        else
            log_ok "Config appears to be configured"
        fi
    fi

    # Generate JWT secret
    JWT_SECRET=$(python3 -c "import secrets; print(secrets.token_hex(64))" 2>/dev/null || echo "FALLBACK_$(date +%s)")
    log_info "Example JWT Secret (64 chars):"
    echo -e "  ${BOLD}$JWT_SECRET${NC}"
    echo

    log_warn "⚠️  SECURITY REMINDER:"
    echo "  - NEVER share your API keys or secrets"
    echo "  - NEVER commit config.json to version control"
    echo "  - Use .env file for production secrets"
    echo "  - Enable 2FA on your Binance account"

    log_ok "Secret generation complete"
}

# ============================================================
# STEP 4: VERIFY FILES
# ============================================================

verify_files() {
    log_step "STEP 4: Verifying Files"

    local errors=0

    # Check config
    if [ ! -f "$CONFIG" ]; then
        log_error "Missing: $CONFIG"
        errors=$((errors+1))
    else
        log_ok "Config: $CONFIG"
    fi

    # Check strategy
    if [ ! -f "$STRATEGY_DIR/BTCAdvStrategy.py" ]; then
        log_error "Missing: $STRATEGY_DIR/BTCAdvStrategy.py"
        errors=$((errors+1))
    else
        log_ok "Strategy: $STRATEGY_DIR/BTCAdvStrategy.py"
    fi

    # Verify strategy syntax
    if [ -f "$STRATEGY_DIR/BTCAdvStrategy.py" ]; then
        python3 -c "
import ast
with open('$STRATEGY_DIR/BTCAdvStrategy.py') as f:
    try:
        ast.parse(f.read())
        print('  Strategy syntax: ✅ VALID')
    except SyntaxError as e:
        print(f'  Strategy syntax: ❌ ERROR: {e}')
        exit(1)
"
    fi

    if [ $errors -gt 0 ]; then
        log_error "Missing $errors required file(s)"
        exit 1
    fi

    log_ok "All files verified"
}

# ============================================================
# STEP 5: DOWNLOAD DATA FOR BACKTESTING
# ============================================================

download_data() {
    log_step "STEP 5: Downloading Historical Data (for Backtesting)"

    if [ -z "$VIRTUAL_ENV" ]; then
        source "$VENV_DIR/bin/activate"
    fi

    log_info "This will download 2 years of BTC/USDT data from Binance..."
    log_info "Timeframe: 1h, 4h, 1d (for multi-timeframe analysis)"
    echo

    freqtrade download-data \
        --config "$CONFIG" \
        --pairs BTC/USDT \
        --timeframe 1h \
        --timerange 20220101- \
        --datadir "$USER_DATA/data" \
        2>/dev/null || log_warn "Download failed or freqtrade not in PATH"

    log_ok "Data download initiated"
    log_info "Note: First run may take 10-30 minutes depending on connection"
}

# ============================================================
# STEP 6: RUN BACKTESTING
# ============================================================

run_backtest() {
    log_step "STEP 6: Running Backtesting"

    if [ -z "$VIRTUAL_ENV" ]; then
        source "$VENV_DIR/bin/activate"
    fi

    log_info "Backtesting BTC/USDT with advanced strategy..."
    log_info "Period: 2022-01-01 to 2024-12-31"
    log_info "Initial Capital: 1000 USDT"
    echo

    freqtrade backtesting \
        --config "$CONFIG" \
        --strategy BTCAdvStrategy \
        --strategy-path "$STRATEGY_DIR" \
        --timerange 20220101-20241231 \
        --dry-run-wallet 1000 \
        --timerange 20230101-20241231 \
        --export trades \
        --export-filename "$USER_DATA/backtest_results/btc_adv_$(date +%Y%m%d).json" \
        2>/dev/null || {
            log_warn "Backtesting command failed or freqtrade not in PATH"
            log_info "You can run manually with:"
            echo "  freqtrade backtesting --config $CONFIG --strategy BTCAdvStrategy"
        }

    log_ok "Backtesting complete"
    log_info "Results saved to: $USER_DATA/backtest_results/"
}

# ============================================================
# STEP 7: HYPEROPT OPTIMIZATION
# ============================================================

run_hyperopt() {
    log_step "STEP 7: Hyperopt Optimization (Optional)"

    if [ -z "$VIRTUAL_ENV" ]; then
        source "$VENV_DIR/bin/activate"
    fi

    log_info "Running hyperopt to find optimal parameters..."
    log_info "This will take 30-60 minutes"
    echo
    log_warn "Note: Run hyperopt only after verifying strategy works in backtest"
    echo

    read -p "Continue with hyperopt? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        log_info "Skipping hyperopt"
        return 0
    fi

    freqtrade hyperopt \
        --config "$CONFIG" \
        --strategy BTCAdvStrategy \
        --strategy-path "$STRATEGY_DIR" \
        --timerange 20230101-20240601 \
        --dry-run-wallet 1000 \
        --hyperopt-loss SharpeHyperOptProfit \
        --epochs 300 \
        --spaces buy sell roi stoploss \
        --output "$USER_DATA/hyperopts/" \
        2>/dev/null || log_warn "Hyperopt failed or freqtrade not in PATH"

    log_ok "Hyperopt complete"
}

# ============================================================
# STEP 8: START TRADING BOT
# ============================================================

start_bot() {
    log_step "STEP 8: Starting Trading Bot"

    local mode=$1

    if [ -z "$VIRTUAL_ENV" ]; then
        source "$VENV_DIR/bin/activate"
    fi

    # Check if dry_run is enabled
    DRY_RUN=$(python3 -c "import json; c=json.load(open('$CONFIG')); print('true' if c.get('dry_run',True) else 'false')")

    if [ "$DRY_RUN" == "true" ]; then
        log_warn "⚠️  DRY RUN MODE ENABLED"
        log_info "All trades will be simulated. No real money used."
        echo
    else
        log_error "🚨 REAL TRADING MODE"
        log_error "Bot will use REAL money from your exchange account!"
        echo
        read -p "Are you absolutely sure? (type 'YES_I_UNDERSTAND'): " -r
        echo
        if [ "$REPLY" != "YES_I_UNDERSTAND" ]; then
            log_info "Cancelled"
            exit 0
        fi
    fi

    echo
    log_info "Starting freqtrade bot..."
    log_info "Press Ctrl+C to stop"
    echo

    freqtrade trade \
        --config "$CONFIG" \
        --strategy BTCAdvStrategy \
        --strategy-path "$STRATEGY_DIR" \
        --freqaimodel none
}

# ============================================================
# STEP 9: TELEGRAM COMMANDS REFERENCE
# ============================================================

show_telegram_help() {
    log_step "STEP 9: Telegram Commands"

    echo -e "${BOLD}Available Telegram Bot Commands:${NC}"
    echo
    echo "  /start             - Start the bot"
    echo "  /stop              - Stop the bot"
    echo "  /status            - Show current trade status"
    echo "  /trades            - Show trade history"
    echo "  /profit            - Show profit/loss summary"
    echo "  /daily 3           - Show 3-day performance report ⭐"
    echo "  /balance           - Show account balance"
    echo "  /whitelist         - Show trading pairs"
    echo "  /blacklist         - Show blacklisted pairs"
    echo "  /forcesell BTC/USDT - Force close trade"
    echo "  /forcebuy BTC/USDT  - Force open trade"
    echo "  /logs              - Get bot logs"
    echo "  /help              - Show all commands"
    echo
    echo -e "${BOLD}3-DAY REPORT: Use /daily 3 every 3 days as requested${NC}"
}

# ============================================================
# MAIN MENU
# ============================================================

show_menu() {
    clear
    echo -e "${CYAN}"
    echo "╔══════════════════════════════════════════════════════════════╗"
    echo "║     🤖 FREQTRADE BTC TRADING BOT - MANAGEMENT CONSOLE       ║"
    echo "║                                                              ║"
    echo "║  Advanced Multi-Indicator Strategy v2.0                      ║"
    echo "║  Capital: \$1,000 USDT | Pair: BTC/USDT | Timeframe: 1H      ║"
    echo "╚══════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    echo
    echo "  1)  🚀 Full Setup (install deps + verify files)"
    echo "  2)  📊 Download historical data"
    echo "  3)  🔬 Backtesting (test strategy)"
    echo "  4)  ⚡ Hyperopt (optimize parameters)"
    echo "  5)  🎮 Start Bot - DRY RUN (simulated trading)"
    echo "  6)  💰 Start Bot - REAL TRADING ⚠️"
    echo "  7)  📱 Show Telegram Commands"
    echo "  8)  🔒 Security Checklist"
    echo "  9)  📖 View Strategy Info"
    echo "  0)  ❌ Exit"
    echo
    echo -n "Select option: "
}

# ============================================================
# MAIN ENTRY POINT
# ============================================================

main() {
    # Check if specific step was requested via command line
    case "${1:-}" in
        --setup)        check_requirements; setup_venv; install_deps; generate_secrets; verify_files ;;
        --backtest)     verify_files; run_backtest ;;
        --hyperopt)     verify_files; run_hyperopt ;;
        --dry-run)      verify_files; start_bot "dry" ;;
        --real)         verify_files; start_bot "real" ;;
        --download)     download_data ;;
        --verify)       verify_files ;;
        *)              show_menu ;;
    esac

    # If no args, show interactive menu
    if [ -z "${1:-}" ]; then
        while true; do
            show_menu
            read -n 1 -r
            echo
            echo

            case $REPLY in
                1)  check_requirements; setup_venv; install_deps; generate_secrets; verify_files; download_data ;;
                2)  download_data ;;
                3)  verify_files; run_backtest ;;
                4)  verify_files; run_hyperopt ;;
                5)  verify_files; start_bot "dry" ;;
                6)  verify_files; start_bot "real" ;;
                7)  show_telegram_help ;;
                8)  show_security_checklist ;;
                9)  show_strategy_info ;;
                0)  echo "Goodbye!"; exit 0 ;;
                *)  log_error "Invalid option";;
            esac

            echo
            echo -n "Press Enter to continue..."
            read -r
        done
    fi
}

# ============================================================
# ADDITIONAL HELPERS
# ============================================================

show_security_checklist() {
    log_step "SECURITY CHECKLIST"
    echo
    echo -e "${BOLD}Before running real trading, verify:${NC}"
    echo
    echo "  [ ] Changed default JWT secret (64 char random string)"
    echo "  [ ] Changed default API password (strong, unique)"
    echo "  [ ] Set exchange API key (Binance) with Spot trading enabled"
    echo "  [ ] API key has NO withdrawal permissions"
    echo "  [ ] Telegram bot configured with your chat_id"
    echo "  [ ] 2FA enabled on Binance account"
    echo "  [ ] dry_run = true initially (test first!)"
    echo "  [ ] config.json NOT committed to git/public"
    echo "  [ ] .gitignore includes config.json"
    echo
    echo -e "${RED}⚠️  NEVER share your API secrets!${NC}"
    echo -e "${RED}⚠️  ALWAYS test with dry_run first!${NC}"
    echo
}

show_strategy_info() {
    log_step "STRATEGY INFORMATION"
    echo
    echo -e "${BOLD}BTC Advanced Strategy v2.0${NC}"
    echo
    echo "📊 Indicators Used:"
    echo "   • RSI (14, 28) - Momentum"
    echo "   • MACD (12, 26, 9) - Trend"
    echo "   • Bollinger Bands - Volatility"
    echo "   • EMA (9, 21, 50, 100, 200) - Trend"
    echo "   • Supertrend - Dynamic Support/Resistance"
    echo "   • ADX + DI - Trend Strength"
    echo "   • ATR - Volatility"
    echo "   • VWAP - Volume Weighted Price"
    echo "   • MFI - Money Flow"
    echo "   • Stochastic RSI - Momentum"
    echo "   • CCI, Williams %R, ROC"
    echo "   • Awesome Oscillator"
    echo "   • Candlestick Patterns (Doji, Hammer, Shooting Star)"
    echo
    echo "⏰ Timeframes:"
    echo "   • 1H - Main trading signal"
    echo "   • 4H - Medium trend confirmation"
    echo "   • 1D - Long trend confirmation"
    echo
    echo "🎯 Entry Conditions:"
    echo "   • A: RSI Oversold + MACD Reversal"
    echo "   • B: EMA Golden Cross + Pullback"
    echo "   • C: Strong Momentum Breakout"
    echo "   • D: Bollinger Squeeze + Expansion"
    echo
    echo "🛡️ Risk Management:"
    echo "   • Max Loss: -5% stoploss"
    echo "   • Trailing Stop: +1% lock after +2% profit"
    echo "   • Take Profit: 3% → 0.5% ladder"
    echo "   • Cooldown: 4 candles between trades"
    echo "   • Max 3 trades per 60 candles"
    echo
    echo "📈 Exit Signals:"
    echo "   • A: RSI Overbought (70+)"
    echo "   • B: EMA Death Cross"
    echo "   • C: Profit Taking (RSI 80+)"
    echo "   • D: VWAP Reversal"
    echo "   • E: Trailing Stop Lock"
    echo
}

# Run main
main "$@"
