import asyncio
import logging
import mysql.connector
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
    ConversationHandler
)
from telegram import ReplyKeyboardMarkup
import time
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

BOT_TOKEN = "7269901963:AAFSobXflrhA9i52SMhsKLF-IOAdzPYRpTg"
CHAT_ID = 702781188
STAMP = "!! Supreme Leader Yoav Shpin !!"


# Connect to MySQL
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="stamper_db"
    )


mydb = get_db_connection()
cursor = mydb.cursor()


# Commands


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("Set Stamp", callback_data="set_stamp")],
        [InlineKeyboardButton("Help", callback_data="help")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("ברוך הבא! בחר פעולה:", reply_markup=reply_markup)


# Define states a conversation is like a flowchart: the user is at a certain point (a "state") in the conversation,
# and their next message determines what happens next.
ASK_STAMP = 1


async def stamp_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if update.message:
            await update.message.reply_text("מה אתה רוצה שתהיה החתימה שלך?")
        elif update.callback_query:
            await update.callback_query.message.reply_text("מה אתה רוצה שתהיה החתימה שלך?")
            await update.callback_query.answer()
        print(f"ASK_STEMP:{ASK_STAMP}     time:{time.time()}")
        return ASK_STAMP


#### END COMMANDS ####


#### stamps ####


async def check_stamp(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat.id
    if not context.user_data.get("checked_stamp",
                                 False):  # if never checked, checks in th db for the user stamp and updates it in the dic
        try:
            mydb = get_db_connection()
            cursor = mydb.cursor()
            cursor.execute('SELECT user_stamp FROM stamper_users WHERE chat_id = %s', (chat_id,))
            stamp = cursor.fetchone()[0]
            cursor.close()
            mydb.close()
            context.user_data["checked_stamp"] = True
            context.user_data["stamp"] = stamp
            return stamp
        except Exception as e:
            print(f'cannot get user {chat_id} stamp!')
            context.user_data["stamp"] = ""
            context.user_data["checked_stamp"] = False
            return ""
    else:  # if already checked
        return context.user_data.get("checked_stamp", False)


async def receive_stamp(update: Update, context: ContextTypes.DEFAULT_TYPE):
    print("RECEIVED STAMP FUNCTION")
    stamp_text = update.message.text
    chat_id = update.message.chat.id
    if not context.user_data.get("checked_stamp", False):  # user doesnt have stamp - insert
        try:
            mydb = get_db_connection()
            cursor = mydb.cursor()
            cursor.execute(
                "INSERT INTO stamper_users (chat_id, user_stamp) VALUES (%s, %s)",
                (chat_id, stamp_text)
            )
            mydb.commit()
            await update.message.reply_text(f"Stamp set to: {stamp_text}")
            context.user_data["stamp"] = stamp_text
        except Exception as e:
            print(e)
            print("Didn't succseed to insert new stamp - trying to update...")
            try:
                mydb = get_db_connection()
                cursor = mydb.cursor()
                cursor.execute(
                    "UPDATE stamper_users SET user_stamp = %s WHERE chat_id = %s ",
                    (stamp_text, chat_id)
                )
                mydb.commit()

                await update.message.reply_text(f"Stamp set to: {stamp_text}")
                print(f' Stamp set to: {stamp_text} time:{time.time()}')
                context.user_data["stamp"] = stamp_text
            except Exception as e:
                print(e)
                await update.message.reply_text("בעיה עם החתימה")
        finally:
            cursor.close()
            mydb.close()
    else:  # user want to update it
        try:
            mydb = get_db_connection()
            cursor = mydb.cursor()
            cursor.execute(
                "UPDATE stamper_users SET user_stamp = %s WHERE chat_id = %s ",
                (stamp_text, chat_id)
            )
            mydb.commit()

            await update.message.reply_text(f"Stamp set to: {stamp_text}")
            print(f' Stamp set to: {stamp_text} time:{time.time()}')
            context.user_data["stamp"] = stamp_text
        except Exception as e:
            print(e)
            await update.message.reply_text("בעיה עם החתימה")
        finally:
            cursor.close()
            mydb.close()

    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Cancelled.")
    return ConversationHandler.END


# Responses
async def handle_response(context: ContextTypes.DEFAULT_TYPE, text: str) -> str:
    stamp = context.user_data.get("stamp", "")
    return text + "\n" + "\n" + stamp


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message_type: str = update.message.chat.type
    text: str = update.message.text
    await check_stamp(update, context)  # make sure have the current stamp in the dic
    print(f'User {update.message.chat.id} in {message_type}: "{text}"    time: {time.time()}')
    response: str = await handle_response(context, text)
    print('Bot: ', response)
    await update.message.reply_text(response)


from telegram.ext import CallbackQueryHandler


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "set_stamp":
        return await stamp_command(update, context)

    elif query.data == "help":
        await query.message.reply_text("זה בוט שמוסיף חתימה לכל הודעה שתשלח.")

    else:
        await query.message.reply_text("לא הבנתי את הבחירה.")


if __name__ == '__main__':
    print("STRATS")
    app = Application.builder().token(BOT_TOKEN).build()

    # Commands
    app.add_handler(CommandHandler("start", start_command))


    # Conversations
    conv_handler = ConversationHandler(
        entry_points=[
            CommandHandler("stamp", stamp_command),
            CallbackQueryHandler(stamp_command, pattern="^set_stamp$")  # button here
        ],
        states={
            ASK_STAMP: [MessageHandler(~filters.COMMAND, receive_stamp)]
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    # Messages

    app.add_handler(conv_handler)  # add first
    app.add_handler(MessageHandler(filters.TEXT, handle_message))  # add after

    # TODO: handle update stamp - V
    # TODO: formmating, check for interactive bot -v
    # TODO: uplaod for cloud?
    # TODO: github
    #TODO: fix error - sometimes it write problem with signature for no reason
    # Polls the bot
    print("Polling...")
    app.run_polling(poll_interval=1)
