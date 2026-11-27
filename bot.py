import logging
import requests
from telegram import Update, BotCommand, BotCommandScopeChat, BotCommandScopeDefault
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, filters

# --- YAHAN APNI DETAILS DAALEIN ---
BOT_TOKEN = "8980438074:AAGw6bawtS0YyLBn8y4yCycrpb95iB5_KgM"
OWNER_ID = 8980438074  # Apni Telegram Numeric ID yahan daalein

# API Details
API_URL = "https://api.darknetwork.site/index.php?api=number_info_api&key=key_number_info_d3df4d63aafa1171fe7aa0c910a1eb5a&q={number}"

# Logging setup
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# --- 1. START COMMAND (Sabke liye) ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_text = (
        "👋 **Welcome to Number Info Bot!**\n\n"
        "Main aapko kisi bhi mobile number ki details nikal kar deta hu.\n\n"
        "✅ **Use karne ka tarika:**\n"
        "👉 `/num 9950076249` (Apna 10 digit number daalein)"
    )
    await update.message.reply_text(welcome_text, parse_mode="Markdown")

# --- 2. NUMBER LOOKUP (Sabke liye) ---
async def num_lookup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("❌ Please number daalein. Jaise: `/num 9876543210`", parse_mode="Markdown")
        return

    number = context.args[0]
    if not number.isdigit() or len(number) != 10:
        await update.message.reply_text("❌ Invalid Number! Sirf 10 digit ka number daalein.")
        return

    processing_msg = await update.message.reply_text(f"🔍 Number `{number}` ki details nikali ja rahi hain...", parse_mode="Markdown")

    try:
        response = requests.get(API_URL.format(number=number), timeout=15)
        data = response.json()

        if response.status_code == 200 and data.get("status") == "success" and data.get("count", 0) > 0:
            # Pehla record nikal rahe hain
            record = data["data"][0]
            
            result_text = (
                f"✅ **Number Details Found**\n\n"
                f"📱 **Mobile:** `{record.get('mobile', 'N/A')}`\n"
                f"👤 **Name:** {record.get('name', 'N/A')}\n"
                f"👨 **Father's Name:** {record.get('fname', 'N/A')}\n"
                f"📍 **Address:** {record.get('address', 'N/A')}\n"
                f"📞 **Alt Number:** `{record.get('alt', 'N/A')}`\n"
                f"📡 **Circle:** {record.get('circle', 'N/A')}\n"
                f"🆔 **ID:** `{record.get('id', 'N/A')}`"
            )
            await processing_msg.edit_text(result_text, parse_mode="Markdown")
        else:
            await processing_msg.edit_text("❌ Data nahi mila ya API mein error hai.")

    except requests.exceptions.RequestException as e:
        logger.error(f"API Error: {e}")
        await processing_msg.edit_text("⚠️ API se connect nahi ho paya. Baad mein try karein.")
    except Exception as e:
        logger.error(f"Error: {e}")
        await processing_msg.edit_text("⚠️ Kuch gadbad ho gayi.")

# --- 3. OWNER/ADMIN COMMAND (Sirf Aapke liye) ---
# Is command ko sirf aap (OWNER_ID) chala sakte hain.
async def admin_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Yeh check lagaya gaya hai ki sirf owner hi ise chala sake
    if update.effective_user.id != OWNER_ID:
        await update.message.reply_text("❌ Access Denied! Yeh command sirf Owner ke liye hai.")
        return
    
    await update.message.reply_text("📊 **Admin Panel**\n\nBot abhi active hai aur bilkul theek chal raha hai.\nAap ise freely use kar sakte hain.")

# --- 4. SETUP COMMANDS (Public vs Owner) ---
async def post_init(application):
    # Public commands jo sabko dikhenge
    await application.bot.set_my_commands([
        BotCommand("start", "Bot ko start karein"),
        BotCommand("num", "Number ki details nikalne ke liye")
    ], scope=BotCommandScopeDefault())

    # Admin commands jo sirf aapko dikhenge (Hide from public)
    await application.bot.set_my_commands([
        BotCommand("start", "Bot ko start karein"),
        BotCommand("num", "Number lookup"),
        BotCommand("stats", "Admin Panel (Sirf Owner ke liye)")
    ], scope=BotCommandScopeChat(6236556853))

# --- 5. MAIN FUNCTION ---
def main():
    print("Bot Start ho raha hai...")
    app = ApplicationBuilder().token(8980438074:AAGw6bawtS0YyLBn8y4yCycrpb95iB5_KgM).post_init(post_init).build()

    # Handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("num", num_lookup))
    
    # Owner-only command ke liye filter lagaya gaya hai
    app.add_handler(CommandHandler("stats", admin_stats, filters=filters.User(OWNER_ID)))

    print("Bot chal raha hai! (Press Ctrl+C to stop)")
    app.run_polling()

# 6. Run
if __name__ == "__main__":
    main()
