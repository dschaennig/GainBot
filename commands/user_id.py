# This is the file for the user_id-command

def user_id(bot, message):
    bot.reply_to(message, "This is your Telegram user ID: " + str(message.from_user.id))