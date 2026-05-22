# ============================
# ROGUE GAMING — TELEGRAM BOT
# ============================
# Render.com'da bepul ishlaydi!

import os
import json
from datetime import datetime
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

# ─── CONFIG ───────────────────────────────────────────────────────────────────
BOT_TOKEN  = os.environ.get("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
ADMIN_IDS  = [8562334229, 5523761749]   # Admin Telegram ID lari
USERS_FILE = "users.json"
# ──────────────────────────────────────────────────────────────────────────────

# ---- Users storage ----
def load_users():
    try:
        with open(USERS_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)

def register_user(user):
    users = load_users()
    uid = str(user.id)
    users[uid] = {
        "id": user.id,
        "name": user.full_name,
        "username": user.username or "",
        "joined": users.get(uid, {}).get("joined", datetime.now().isoformat())
    }
    save_users(users)

def is_admin(user_id):
    return user_id in ADMIN_IDS

# ─────────────────────────────────────────────────────────────────────────────
# /start
# ─────────────────────────────────────────────────────────────────────────────
async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    register_user(user)
    await update.message.reply_text(
        f"👾 Salom, <b>{user.first_name}</b>!\n\n"
        f"<b>Rogue Gaming</b> botiga xush kelibsiz.\n"
        f"Buyurtmalaringiz shu bot orqali keladi. 🎮",
        parse_mode="HTML"
    )

# ─────────────────────────────────────────────────────────────────────────────
# /buyurtmalar — Admin: hamma buyurtmalar (bu botda botga kelgan xabarlar)
# ─────────────────────────────────────────────────────────────────────────────
async def buyurtmalar(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ Siz admin emassiz.")
        return
    await update.message.reply_text(
        "📦 Buyurtmalar to'g'ridan-to'g'ri ushbu chatga keladi.\n"
        "Har bir yangi buyurtma xabar sifatida ko'rinadi.\n\n"
        "Agar ko'p buyurtmalar bo'lsa, chat tarixini ko'ring.",
        parse_mode="HTML"
    )

# ─────────────────────────────────────────────────────────────────────────────
# /odam — Admin: ro'yxatdagi foydalanuvchilar
# ─────────────────────────────────────────────────────────────────────────────
async def odam(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ Siz admin emassiz.")
        return
    users = load_users()
    if not users:
        await update.message.reply_text("Hali hech kim /start bosmagan.")
        return
    lines = [f"👥 <b>Jami foydalanuvchilar: {len(users)}</b>\n"]
    for u in list(users.values())[:50]:   # max 50 ko'rsatiladi
        uname = f"@{u['username']}" if u['username'] else "username yo'q"
        lines.append(f"• <b>{u['name']}</b> ({uname}) — ID: {u['id']}")
    await update.message.reply_text("\n".join(lines), parse_mode="HTML")

# ─────────────────────────────────────────────────────────────────────────────
# /xabar <matn> — Admin: hammaga xabar yuboradi
# ─────────────────────────────────────────────────────────────────────────────
async def xabar(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ Siz admin emassiz.")
        return
    if not ctx.args:
        await update.message.reply_text("Ishlatish: /xabar <matn>")
        return
    text = " ".join(ctx.args)
    users = load_users()
    ok, fail = 0, 0
    for uid in users:
        try:
            await ctx.bot.send_message(
                chat_id=int(uid),
                text=f"📢 <b>Rogue Gaming:</b>\n\n{text}",
                parse_mode="HTML"
            )
            ok += 1
        except:
            fail += 1
    await update.message.reply_text(
        f"✅ Yuborildi: {ok} ta\n❌ Yuborilmadi: {fail} ta"
    )

# ─────────────────────────────────────────────────────────────────────────────
# Unknown messages
# ─────────────────────────────────────────────────────────────────────────────
async def unknown(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    register_user(user)
    # Echo yoki ignore
    pass

# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start",       start))
    app.add_handler(CommandHandler("buyurtmalar", buyurtmalar))
    app.add_handler(CommandHandler("odam",        odam))
    app.add_handler(CommandHandler("xabar",       xabar))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, unknown))
    print("Bot ishga tushdi...")
    app.run_polling()
