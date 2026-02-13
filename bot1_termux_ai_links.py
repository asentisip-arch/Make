from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters, ContextTypes
import requests
import re
from deep_translator import GoogleTranslator

# ===== CONFIG =====
import os
BOT_TOKEN = os.getenv("BOT_TOKEN")
BINANCE_TICKER = "https://api.binance.com/api/v3/ticker/price"
symbols_cache = {}

# ===== Shortcut Links (Keyword-based) =====
KEYWORD_LINKS = {
    "nft": [
        "https://opensea.io",
        "https://magiceden.io",
        "https://rarible.com"
    ],
    "bridge": [
        "https://jumper.exchange",
        "https://relay.li.fi",
        "https://gas.zip"
    ],
    "swap": [
        "https://pancakeswap.finance",
        "https://1inch.io",
        "https://uniswap.org"
    ],
    "explorer": [
        "https://bscscan.com",
        "https://etherscan.io",
        "https://polygonscan.com"
    ],
    "wallet": [
        "https://metamask.io",
        "https://trustwallet.com",
        "https://coinbase.com/wallet"
    ],
    "learn": [
        "https://academy.binance.com",
        "https://coinmarketcap.com/alexandria",
        "https://coingecko.com/en/learn"
    ],
}

# ===== LOAD BINANCE SYMBOLS =====
def load_binance():
    global symbols_cache
    try:
        data = requests.get(BINANCE_TICKER, timeout=10).json()
        symbols_cache = {coin["symbol"]: float(coin["price"]) for coin in data if "USDT" in coin["symbol"] or "BUSD" in coin["symbol"]}
        print(f"✅ Binance symbols loaded: {len(symbols_cache)}")
    except Exception as e:
        print("❌ Binance load failed:", e)

# ===== HELPERS =====
def get_price(symbol: str):
    s1 = symbol.upper() + "USDT"
    s2 = symbol.upper() + "BUSD"
    if s1 in symbols_cache:
        return symbols_cache[s1]
    if s2 in symbols_cache:
        return symbols_cache[s2]
    return None

def process_coin_math(text: str) -> str:
    match = re.match(r"([\d\.]+)\s*([A-Za-z0-9]+)", text.strip())
    if not match:
        return None
    amount, coin = match.groups()
    price = get_price(coin)
    if not price:
        return None
    try:
        tot = round(float(amount) * price, 6)
        return f"{amount} {coin.upper()} = {tot} USD 💸"
    except:
        return None

def process_math(text: str) -> str:
    if re.match(r"^[\d\.\+\-\*\/\(\)\s]+$", text.strip()):
        try:
            r = eval(text.strip(), {"__builtins__": {}})
            return f"{text.strip()} = {r} 💯"
        except:
            return None
    return None

def translate_eng(text: str) -> str:
    if re.search(r"[က-႟]", text):
        return None
    try:
        t = GoogleTranslator(source="auto", target="my").translate(text)
        return "🤖 " + t
    except:
        return None

def is_noise(text: str) -> bool:
    tiny_noise = ["ok","lol","hi","hey","bro","yea","yo","hmm"]
    txt = text.lower().strip()
    return txt in tiny_noise or len(txt) < 2

def check_safe_links(text: str) -> str:
    key = text.strip().lower()
    if key in KEYWORD_LINKS:
        urls = KEYWORD_LINKS[key]
        return f"🔗 Official links for '{key}':\n" + "\n".join(urls)
    return None

# ===== CHAT HANDLER =====
async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message.text.strip()
    if not msg:
        return

    if update.message.chat.type in ["group","supergroup"]:
        if is_noise(msg):
            return

    reply = check_safe_links(msg) or process_coin_math(msg) or process_math(msg) or translate_eng(msg)
    if reply:
        await update.message.reply_text(reply)

# ===== /start =====
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🔹 Binance Smart Bot running!\n"
        "Send coin amount (e.g., 1 ETH), math, English sentences, or type keywords:\n"
        "- nft / bridge / swap / explorer / wallet / learn"
    )

# ===== MAIN =====
def main():
    load_binance()
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))
    print("🤖 Binance Smart Bot running...")
    app.run_polling()

if __name__ == "__main__":
    main()
