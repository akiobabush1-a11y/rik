import random
import string
from supabase import create_client
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

# ---------------------------------------------------------
# CONFIG — PUT YOUR KEYS HERE
# ---------------------------------------------------------

TELEGRAM_BOT_TOKEN = "7563273848:AAEpyb1KHZW2my8hgvsxzsHhHxTbPjw_9QQ"

SUPABASE_URL = "https://kprwxjsvysezgadypxkh.supabase.co"

# ⚠️ USE SERVICE ROLE KEY
SUPABASE_SERVICE_ROLE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Imtwcnd4anN2eXNlemdhZHlweGtoIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc2MzQ0NDA2MCwiZXhwIjoyMDc5MDIwMDYwfQ.D2tTEdhiiYZuk1gaxkPNnwkuTG2ijMMCAbNmKMlqQgQ"

# Admin Telegram User IDs (ONLY THESE CAN USE THE BOT)
ADMINS = {
    5110224851,     # <-- replace with your Telegram ID
    6649502398      # <-- replace with second admin ID
}

# Initialize Supabase client
supabase = create_client(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY)

# Track which admin is currently inputting details
waiting_for_details = {}

# ---------------------------------------------------------
# Helpers
# ---------------------------------------------------------

def generate_key(length=40):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))


def is_admin(user_id):
    return user_id in ADMINS


# ---------------------------------------------------------
# Handlers
# ---------------------------------------------------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    # Reject non-admins
    if not is_admin(user_id):
        await update.message.reply_text("❌ You are not allowed to use this bot.")
        return

    waiting_for_details[user_id] = True

    await update.message.reply_text(
        "*Rekus Key Generator*\n\n"
        "Send your details in this format:\n"
        "`<device_id>, <username>`\n\n"
        "Example:\n"
        "`9b2b7db0c53b4528, reku`",
        parse_mode="Markdown"
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text.strip()

    # Reject non-admins always
    if not is_admin(user_id):
        await update.message.reply_text("❌ You are not allowed to use this bot.")
        return

    # Only accept input if admin previously used /start
    if user_id not in waiting_for_details:
        return

    # Ensure input format
    if "," not in text:
        await update.message.reply_text("❌ Invalid format.\nUse `<device_id>, <username>`")
        return

    # Parse
    try:
        dev_id, username = [x.strip() for x in text.split(",", 1)]
    except:
        await update.message.reply_text("❌ Could not parse. Try again.")
        return

    # Generate random key
    new_key = generate_key()

    # Store in Supabase
    try:
        supabase.table("users").upsert({
            "username": username,
            "dev_id": dev_id,
            "key": new_key
        }).execute()

        await update.message.reply_text(
            f"*Key Generated!*\n\n"
            f"Username: `{username}`\n"
            f"Device ID: `{dev_id}`\n"
            f"Key: `{new_key}`",
            parse_mode="Markdown"
        )

    except Exception as e:
        await update.message.reply_text(f"❌ Database Error:\n`{str(e)}`")

    # Clear waiting status
    waiting_for_details.pop(user_id, None)


# ---------------------------------------------------------
# App Start
# ---------------------------------------------------------

def main():
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("Bot running...")
    app.run_polling()


if __name__ == "__main__":
    main()
