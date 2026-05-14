import random
import logging
import json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes, ConversationHandler
)

TOKEN = "8839913727:AAE9zPHcm-fqfA1U44xyug8pxMY80H889jE"
CHANNEL_ID = -1002197944817
TOPIC_ID = 28676
CREATOR_CHAT_ID = 6663013023

WAITING_FOR_MSG = 1
logging.basicConfig(level=logging.INFO)

with open("media_cache.json", "r") as f:
    cache = json.load(f)

photo_file_ids = cache["photos"]
video_file_ids = cache["videos"]
gif_file_ids = cache["gifs"]

print(f"Loaded {len(photo_file_ids)} photos, {len(video_file_ids)} videos, {len(gif_file_ids)} GIFs")

async def show_menu(chat_id, ctx):
    keyboard = [
        [InlineKeyboardButton("📸 Pics", callback_data="pics"),
         InlineKeyboardButton("🎬 Vids", callback_data="vids")],
        [InlineKeyboardButton("🎭 GIFs", callback_data="gifs"),
         InlineKeyboardButton("ℹ️ Info", callback_data="info")],
        [InlineKeyboardButton("✉️ Message Creator", callback_data="msg_creator")]
    ]
    await ctx.bot.send_message(
        chat_id=chat_id,
        text="Choose an option:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📸 Pics", callback_data="pics"),
         InlineKeyboardButton("🎬 Vids", callback_data="vids")],
        [InlineKeyboardButton("🎭 GIFs", callback_data="gifs"),
         InlineKeyboardButton("ℹ️ Info", callback_data="info")],
        [InlineKeyboardButton("✉️ Message Creator", callback_data="msg_creator")]
    ]
    await update.message.reply_text(
        "👋 Welcome to *Dua Lipa Feeder Bot*!\n\nChoose an option below:",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def button_handler(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "pics":
        if photo_file_ids:
            selected = random.sample(photo_file_ids, min(5, len(photo_file_ids)))
            for fid in selected:
                await ctx.bot.forward_message(
                    chat_id=query.message.chat_id,
                    from_chat_id=CHANNEL_ID,
                    message_id=fid
                )
        else:
            await query.message.reply_text("No photos available yet!")
        await show_menu(query.message.chat_id, ctx)

    elif data == "vids":
        if video_file_ids:
            fid = random.choice(video_file_ids)
            await ctx.bot.forward_message(
                chat_id=query.message.chat_id,
                from_chat_id=CHANNEL_ID,
                message_id=fid
            )
        else:
            await query.message.reply_text("No videos available yet!")
        await show_menu(query.message.chat_id, ctx)

    elif data == "gifs":
        if gif_file_ids:
            fid = random.choice(gif_file_ids)
            await ctx.bot.forward_message(
                chat_id=query.message.chat_id,
                from_chat_id=CHANNEL_ID,
                message_id=fid
            )
        else:
            await query.message.reply_text("No GIFs available yet!")
        await show_menu(query.message.chat_id, ctx)

    elif data == "info":
        await query.message.reply_text(
            "ℹ️ *Dua Lipa Feeder Bot*\n\n"
            "This bot randomly serves media from an exclusive collection!\n\n"
            "📸 Pics — Random photo\n"
            "🎬 Vids — Random video\n"
            "🎭 GIFs — Random GIF\n"
            "✉️ Message Creator — Send feedback",
            parse_mode="Markdown"
        )
        await show_menu(query.message.chat_id, ctx)

    elif data == "msg_creator":
        await query.message.reply_text(
            "✍️ Type your message and I'll forward it to the creator:"
        )
        return WAITING_FOR_MSG

async def receive_creator_msg(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text = update.message.text
    await ctx.bot.send_message(
        CREATOR_CHAT_ID,
        f"📨 *Message from @{user.username} (ID: {user.id}):*\n\n{text}",
        parse_mode="Markdown"
    )
    await update.message.reply_text("✅ Message sent to the creator!")
    await show_menu(update.effective_chat.id, ctx)
    return ConversationHandler.END

async def handle_channel_post(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    msg = update.channel_post or update.message
    if msg and msg.chat_id == CHANNEL_ID and msg.message_thread_id == TOPIC_ID:
        if msg.photo:
            photo_file_ids.append(msg.message_id)
        elif msg.animation:
            gif_file_ids.append(msg.message_id)
        elif msg.video:
            video_file_ids.append(msg.message_id)
        with open("media_cache.json", "w") as f:
            json.dump({"photos": photo_file_ids, "videos": video_file_ids, "gifs": gif_file_ids}, f)
        print(f"New media cached: {msg.message_id}")

def main():
    app = ApplicationBuilder().token(TOKEN).build()

    conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(button_handler, pattern="msg_creator")],
        states={
            WAITING_FOR_MSG: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_creator_msg)
            ]
        },
        fallbacks=[],
        per_message=False
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(conv)
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.ALL & filters.ChatType.CHANNEL, handle_channel_post))

    print("Bot is running...")
    app.run_polling(stop_signals=None)

if __name__ == "__main__":
    main()
