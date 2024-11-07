# This is the file for the date-command


from datetime import datetime

def date(bot, message):
    date_time = datetime.fromtimestamp(message.date)
    bot.reply_to(message, "This is the date this message was sent: " + str(message.date) + '\n\n' + date_time.strftime("%d/%m/%Y, %H:%M:%S"))