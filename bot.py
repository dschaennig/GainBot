import telebot
import json
from datetime import datetime
import pathlib

token_file = open("./consts/token.txt", "r")
bot_token = token_file.read()
token_file.close()

exercise_file = open('./consts/exercises.json')
exercise_raw = json.load(exercise_file)
exercises = exercise_raw['exercises']
exercise_file.close()


bot = telebot.TeleBot(bot_token)



# ==================================================================
# Commands
# ==================================================================

@bot.message_handler(commands=['start'])
def send_starter(message):
    bot.reply_to(message, "Welcome to the nice and easy way to track your lifts directly from your phone!\n\n" +
        "If you ever need help, just me a /help message! :)")
    

@bot.message_handler(commands=['help'])
def send_helper(message):
    bot.reply_to(message,
        "Here are all the commands that i know :)\n\n\n" +
        "/start Gives you a nice little welcome message :)\n\n" +
        "/help Sends you this message here\n\n" +
        "/add With this command you add your set to the database! Please use this format:\n" +
        "`/add <exercise_abbreviation> (kg/lbs) <weight> <repetitions>`\n\n" +
        "/exercises Shows you all supported exercises in the databank and their abbreviation\n\n" +
        "/track\\_bw This lets you track your bodyweight with a simple message! Please use this format:\n" +
        "`/track_bw (kg/lbs) <weight>`\n\n" +
        "more commands to be added soon :)",
        parse_mode="markdown"
    )


@bot.message_handler(commands=['user_id'])
def send_user_id(message):
    bot.reply_to(message, "This is your Telegram user ID: " + str(message.from_user.id))


@bot.message_handler(commands=['date'])
def send_user_id(message):
    date_time = datetime.fromtimestamp(message.date)
    bot.reply_to(message, "This is the date this message was sent: " + str(message.date) + '\n\n' + date_time.strftime("%d/%m/%Y, %H:%M:%S"))


@bot.message_handler(commands=['add'])
def add_exercise_to_db(message):
    # message format is like the following:
    # (
    #   command :   '/add'
    #   string :    <exercise>
    #   string :    ('kg'/'lbs')
    #   float :     <weight>
    #   int :       <repetitions>
    # )
    contents = message.text.split(' ')

    # parse the message

    if len(contents) != 5:
        if len(contents) < 5:
            bot.reply_to(message, "Command message in wrong format, too few arguments.\n\n"+
                "Please make sure to follow the right format, use /help to see more :)")
            return None
        elif len(contents) > 5:
            bot.reply_to(message, "Command message in wrong format, too may arguments.\n\n"+
                "Please make sure to follow the right format, use /help to see more :)")
            return None

    if contents[0] != '/add':
        bot.reply_to(message, "Something went wrong here")
        return None
    
    if contents[1] not in list(exercises.keys()):
        bot.reply_to(message, "Sorry, the given exercise is not in my databank :(\n\n"+
            "To view all available exercises, use the /exercises command!")
        return None
    exercise = contents[1]
    
    if contents[2] not in ['kg', 'lbs']:
        bot.reply_to(message, "Sorry, you have given me an unknown weight unit.\n\n" +
            "Please use either `kg` or `lbs` :)", parse_mode="markdown")
        return None
    unit = contents[2]
    
    try:
        weight = float(contents[3])
    except:
        bot.reply_to(message, "Sorry, it seems your weight wasn't given as a floating point number.\n\n" +
            "Please only give me floating point numbers for weight, and be sure to use `.` instead of `,` as a seperator :)",
            parse_mode="markdown")
        
    try:
        reps = int(float(contents[4]))
    except:
        bot.reply_to(message, "Sorry, it seems your repetitions weren't given as a number.\n\n" +
            "Please only give me numbers for repetition, and be sure to use `.` instead of `,` as a seperator :)\n" +
            "(you can give me not whole numbers, but i will round down and store repetitions as whole numbers)",
            parse_mode="markdown")
        
    time = message.date
        

    # create the set

    this_set = {
        'time' : time,
        'exercise' : exercise,
        'weight' : weight,
        'unit' : unit,
        'reps' : reps
    }


    # store in "db"

    if not pathlib.Path("./user_data/" + str(message.from_user.id) + ".json").is_file():
        new_user_file = open("./user_data/" + str(message.from_user.id) + ".json", 'w')
        empty_profile = {
            "sets" : {},
            "body_weight" : {}
        }
        json.dump(empty_profile, new_user_file, indent=4)
        new_user_file.close()

    user_file = open('./user_data/' + str(message.from_user.id) + '.json', 'r')
    user_json = json.load(user_file)
    all_sets = user_json['sets']
    body_weight_history = user_json['body_weight']
    user_file.close()

    set_hash = hash(str(this_set['time']) + this_set['exercise'])
    
    # check if key is already in dict:
    while set_hash in all_sets.keys():
        set_hash += 1

    all_sets[set_hash] = this_set

    new_user_data = {
        'sets' : all_sets,
        'body_weight' : body_weight_history
    }

    user_file = open('./user_data/' + str(message.from_user.id) + '.json', 'w')
    json.dump(new_user_data, user_file, indent=4)
    user_file.close()

    bot.reply_to(message, "This set of " + exercises[exercise] + " for " + str(reps) + " reps with " + str(weight) + unit + " was added to your profile! Good work!")


@bot.message_handler(commands=["track_bw"])
def track_bw_in_db(message):
    # message format is like the following:
    # (
    #   command :   '/track_bw'
    #   string :    ('kg'/'lbs')
    #   float:      <body_weight>
    # )
    contents = message.text.split(' ')

    # parse the message

    if len(contents) != 3:
        if len(contents) < 3:
            bot.reply_to(message, "Command message in wrong format, too few arguments.\n\n"+
                "Please make sure to follow the right format, use /help to see more :)")
            return None
        elif len(contents) > 3:
            bot.reply_to(message, "Command message in wrong format, too may arguments.\n\n"+
                "Please make sure to follow the right format, use /help to see more :)")
            return None

    if contents[0] != '/track_bw':
        bot.reply_to(message, "Something went wrong here")
        return None

    if contents[1] not in ['kg', 'lbs']:
        bot.reply_to(message, "Sorry, you have given me an unknown weight unit.\n\n" +
            "Please use either `kg` or `lbs` :)", parse_mode="markdown")
        return None
    unit = contents[1]

    try:
        body_weight = float(contents[2])
    except:
        bot.reply_to(message, "Sorry, it seems your bodyweight wasn't given as a floating point number.\n\n" +
            "Please only give me floating point numbers for weight, and be sure to use `.` instead of `,` as a seperator :)",
            parse_mode="markdown")    
        return None

    time = message.date

    #create the bodyweight data entry

    this_weight = {
        'time' : time,
        'body_weight' : body_weight,
        'unit' : unit
    }


    #store in "db"

    if not pathlib.Path("./user_data/" + str(message.from_user.id) + ".json").is_file():
        new_user_file = open("./user_data/" + str(message.from_user.id) + ".json", 'w')
        empty_profile = {
            "sets" : {},
            "body_weight" : {}
        }
        json.dump(empty_profile, new_user_file, indent=4)
        new_user_file.close()

    user_file = open('./user_data/' + str(message.from_user.id) + '.json', 'r')
    user_json = json.load(user_file)
    all_sets = user_json['sets']
    body_weight_history = user_json['body_weight']
    user_file.close()

    bw_hash = hash(str(this_weight['time']) + str(this_weight['body_weight']))
    
    # check if key is already in dict:
    while bw_hash in body_weight_history.keys():
        bw_hash += 1

    body_weight_history[bw_hash] = this_weight

    new_user_data = {
        'sets' : all_sets,
        'body_weight' : body_weight_history
    }

    user_file = open('./user_data/' + str(message.from_user.id) + '.json', 'w')
    json.dump(new_user_data, user_file, indent=4)
    user_file.close()

    date_time = datetime.fromtimestamp(message.date)
    bot.reply_to(message, "You tracked your bodyweight of " + str(body_weight) + ' ' + unit + " at " + date_time.strftime("%d/%m/%Y, %H:%M:%S"))


@bot.message_handler(commands=["exercises"])
def send_exercises(message):
    resp = "These are all the available exercises and their corresponding abbreviations\n\n"
    dict_keys = list(exercises.keys())
    dict_keys.sort()
    for key in dict_keys:
        resp += "\n" + key + " : " + exercises[key]
    bot.reply_to(message, resp)
    


bot.infinity_polling()