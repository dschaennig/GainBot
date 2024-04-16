import telebot
import json
from datetime import datetime
import pathlib
from PIL import Image
import io
import public_ip as ip

from matplotlib import pyplot as plt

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
        "/track With this command you track your set to the database! Please use this format:\n" +
        "`/track <exercise_abbreviation> (kg/lbs) <weight> <repetitions>`\n\n" +
        "/exercises Shows you all supported exercises in the databank and their abbreviation\n\n" +
        "/track\\_bw This lets you track your bodyweight with a simple message! Please use this format:\n" +
        "`/track_bw (kg/lbs) <weight>`\n\n" +
        "/show\\_bw Shows a graphically illustrated history of your tracked weights. Please use this format:\n" +
        "`/show_bw <number_of_last_tracked_weigh_ins>`, where the argument is optional. Without argument, I will show your whole history of weigh-ins:)\n\n" +
        "/show Shows a graphically illustrated history of your tracked sets. Please use this format:\n" + 
        "`/show <exercise_abbreviation> <number_of_last_tracked_sets>` where the second argument is optional, and without it I will show you all sets :)\n\n" +
        "/show\\_best Shows a graphically illustrated history of the best sets per day. Please use this format:\n" + 
        "`/show_best <exercise_abbreviation> <number_of_last_tracked_sets>` where the second argument is optional, and without it I will show you all sets :)\n\n" +
        "/get Returns your set history with weights and reps as text. Please use this format:\n" +
        "`/get <exercise_abbreviation> <number_of_last_tracked_sets>` where the second argument is optional, and without it I will show you all sets :)\n\n" +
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


@bot.message_handler(commands=['track'])
def add_exercise_to_db(message):
    # message format is like the following:
    # (
    #   command :   '/track'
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

    if contents[0] != '/track':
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

@bot.message_handler(commands=["show_bw"])
def send_bw_history_graph(message):
    # message is in the following format:
    # (
    #   command : '/show_bw'
    #   integer : <number of days> (optional)
    # )
    contents = message.text.split(' ')
    if len(contents) == 1:
        amount_of_days = -1
    elif len(contents) == 2:
        try:
            amount_of_days = int(float(contents[1]))
        except:
            bot.reply_to(message, "You have given me something other than a number.\n" +
                "Please give me a number for how many of the past bodyweight logs you want to see as a graph or give me nothing to use all logs :)")
            return None  
    else:
        bot.reply_to(message, "You did not use that command correctly. Please use the correct format. Use /help to see the correct format for this command.")
        return None
    
    if not pathlib.Path("./user_data/" + str(message.from_user.id) + ".json").is_file():
        bot.reply_to(message, "You have not created a user file yet. Either track a lift or your bodyweight once to create a user file.\n" + 
            "For help with that, use the /help command to see your options :)")
        return None
    
    user_file = open('./user_data/' + str(message.from_user.id) + '.json', 'r')
    user_json = json.load(user_file)
    body_weight_history = user_json['body_weight']
    user_file.close()

    if len(list(body_weight_history.keys())) == 0:
        bot.reply_to(message, "You have not tracked a bodyweight yet. To be able to create a graph of your bodyweight, you need to track your bodyweight first.\n" + 
            "For help with that, use the /help command to see your options :)")
        return None

    all_weights = [body_weight_history[x] for x in body_weight_history.keys()]

    relevant_timestamps = [x['time'] for x in all_weights]
    relevant_timestamps.sort()

    if amount_of_days != -1:
        relevant_timestamps = relevant_timestamps[- amount_of_days : ]

    relevant_weights = []
    for this_timestamp in relevant_timestamps:
        this_weight = list(filter((lambda x: x['time'] == this_timestamp), all_weights))[0]
        relevant_weights.append(this_weight['body_weight'])

    prepared_timestamps = [ datetime.fromtimestamp(x) for x in relevant_timestamps ]

    plt.clf()
    plt.switch_backend('agg')
    plt.plot(prepared_timestamps, relevant_weights, 'o-', label="weight")

    plt.legend(loc="upper left")
    plt.grid(True, linestyle=":")
    plt.ylabel("weight")
    plt.xlabel("time")
    #plt.savefig('./temp/' + str(message.from_user.id) + ".png")

    fig = plt.gcf()
    buf = io.BytesIO()
    fig.savefig(buf)
    buf.seek(0)
    img = Image.open(buf)

    plt.clf()

    try:
        #photo_to_send = open('./temp/' + str(message.from_user.id) + '.png', 'rb')
        bot.send_photo(message.from_user.id, img)
        return None
    except Exception as error:
        bot.reply_to(message, str(error))
        return None
    


@bot.message_handler(commands=["show"])
def send_exc_history_graph(message):
    # message is in the following format:
    # (
    #   command : '/show'
    #   string  : '<exercise_abbreviation>'
    #   integer : <number of sets> (optional)
    # )
    contents = message.text.split(' ')

    if len(contents) == 2:
        amount_of_days = -1
    elif len(contents)== 3:
        try:
            amount_of_days = int(float(contents[2]))
        except:
            bot.reply_to(message, "You have given me something other than a number.\n" +
                "Please give me a number for how many of the past set logs you want to see as a graph or give me nothing to use all logs :)")
            return None
    else:
        bot.reply_to(message, "You did not use that command correctly. Please use the correct format. Use /help to see the correct format for this command.")
        return None
    
    if contents[1] not in list(exercises.keys()):
        bot.reply_to(message, "Sorry, the given exercise is not in my databank :(\n\n"+
            "To view all available exercises, use the /exercises command!")
        return None
    this_exercise = contents[1]
    
    if not pathlib.Path("./user_data/" + str(message.from_user.id) + ".json").is_file():
        bot.reply_to(message, "You have not created a user file yet. Either track a lift or your bodyweight once to create a user file.\n" + 
            "For help with that, use the /help command to see your options :)")
        return None
    
    user_file = open('./user_data/' + str(message.from_user.id) + '.json', 'r')
    user_json = json.load(user_file)
    all_sets = user_json['sets']
    user_file.close()

    if len(list(all_sets.keys())) == 0:
        bot.reply_to(message, "You have not tracked a set yet. To be able to create a graph of your set progress, you need to track a set first.\n" + 
            "For help with that, use the /help command to see your options :)")
        return None
    
    # filter for the specific exercise given

    all_sets_list = [all_sets[x] for x in all_sets.keys()]

    chosen_exc_sets = list(filter((lambda x: x['exercise'] == this_exercise), all_sets_list))

    relevant_timestamps = [x['time'] for x in chosen_exc_sets]
    relevant_timestamps.sort()

    if amount_of_days != -1:
        relevant_timestamps = relevant_timestamps[ - amount_of_days : ]

    relevant_weights = []
    relevant_reps = []
    for this_timestamp in relevant_timestamps:
        this_weight = list(filter((lambda x: x['time'] == this_timestamp), chosen_exc_sets))[0]
        relevant_weights.append(this_weight['weight'])
        relevant_reps.append(this_weight['reps'])

    formatted_timestamps =[ datetime.fromtimestamp(x) for x in relevant_timestamps ]

    plt.clf()
    plt.switch_backend('agg')

    plt.plot(formatted_timestamps, relevant_weights, '.-', color="darkkhaki", label="weight")
    plt.plot(formatted_timestamps, relevant_reps, '.-', color="orange", label="reps")

    plt.legend(loc="upper left")
    plt.grid(True, linestyle=":")
    
    plt.xlabel("time")

    fig = plt.gcf()
    buf = io.BytesIO()
    fig.savefig(buf)
    buf.seek(0)
    img = Image.open(buf)

    plt.clf()

    try:
        #photo_to_send = open('./temp/' + str(message.from_user.id) + '.png', 'rb')
        bot.send_photo(message.from_user.id, img)
        return None
    except Exception as error:
        bot.reply_to(message, str(error))
        return None
    




@bot.message_handler(commands=["show_best"])
def send_best_set_history_graph(message):
    # message is in the following format:
    # (
    #   command : '/show_best'
    #   string  : '<exercise_abbreviation>'
    #   integer : <number of sets> (optional)
    # )
    contents = message.text.split(' ')

    if len(contents) == 2:
        amount_of_days = -1
    elif len(contents)== 3:
        try:
            amount_of_days = int(float(contents[2]))
        except:
            bot.reply_to(message, "You have given me something other than a number.\n" +
                "Please give me a number for how many of the past set logs you want to see as a graph or give me nothing to use all logs :)")
            return None
    else:
        bot.reply_to(message, "You did not use that command correctly. Please use the correct format. Use /help to see the correct format for this command.")
        return None
    
    if contents[1] not in list(exercises.keys()):
        bot.reply_to(message, "Sorry, the given exercise is not in my databank :(\n\n"+
            "To view all available exercises, use the /exercises command!")
        return None
    this_exercise = contents[1]

    
    if not pathlib.Path("./user_data/" + str(message.from_user.id) + ".json").is_file():
        bot.reply_to(message, "You have not created a user file yet. Either track a lift or your bodyweight once to create a user file.\n" + 
            "For help with that, use the /help command to see your options :)")
        return None
    
    user_file = open('./user_data/' + str(message.from_user.id) + '.json', 'r')
    user_json = json.load(user_file)
    all_sets = user_json['sets']
    user_file.close()

    if len(list(all_sets.keys())) == 0:
        bot.reply_to(message, "You have not tracked a set yet. To be able to create a graph of your set progress, you need to track a set first.\n" + 
            "For help with that, use the /help command to see your options :)")
        return None
    
    # filter for the specific exercise given

    all_sets_list = [all_sets[x] for x in all_sets.keys()]

    chosen_exc_sets = list(filter((lambda x: x['exercise'] == this_exercise), all_sets_list))

    relevant_timestamps = [x['time'] for x in chosen_exc_sets]
    relevant_timestamps.sort()

    # now throw them into a dictionary, where they're grouped by days

    timestamp_dict = {}

    for timestamp in relevant_timestamps:
        if (timestamp // (60*60*24)) not in timestamp_dict.keys():
            timestamp_dict[timestamp // (60*60*24)] = []

        current_list = timestamp_dict[timestamp // (60*60*24)]

        current_list.append(timestamp)

        timestamp_dict[timestamp // (60*60*24)] = current_list
    
    # now find the best set per day
        
    best_sets_timestamps = []
    for key in timestamp_dict.keys():
        sets_this_day = timestamp_dict[key]
        #now find the best set in this. Criteria is biggest weight and then with this weight most reps

        max_set = list(filter((lambda x: x['time'] == sets_this_day[0]), chosen_exc_sets))[0]            
        for timestamp in sets_this_day:
            if list(filter((lambda x: x['time'] == timestamp), chosen_exc_sets))[0]['weight'] > max_set['weight']:
                max_set = list(filter((lambda x: x['time'] == timestamp), chosen_exc_sets))[0]
            elif list(filter((lambda x: x['time'] == timestamp), chosen_exc_sets))[0]['weight'] == max_set['weight']:
                if list(filter((lambda x: x['time'] == timestamp), chosen_exc_sets))[0]['reps'] > max_set['reps']:
                    max_set = list(filter((lambda x: x['time'] == timestamp), chosen_exc_sets))[0]

        best_sets_timestamps.append(max_set['time'])


    relevant_weights = []
    relevant_reps = []

    if amount_of_days != -1:
        best_sets_timestamps = best_sets_timestamps[ - amount_of_days : ]

    
    for this_timestamp in best_sets_timestamps:
        this_weight = list(filter((lambda x: x['time'] == this_timestamp), chosen_exc_sets))[0]
        relevant_weights.append(this_weight['weight'])
        relevant_reps.append(this_weight['reps'])

    formatted_timestamps =[ datetime.fromtimestamp(x) for x in best_sets_timestamps ]

    plt.clf()
    plt.switch_backend('agg')

    plt.plot(formatted_timestamps, relevant_weights, '.-', color="darkkhaki", label="weight")
    plt.plot(formatted_timestamps, relevant_reps, '.-', color="orange", label="reps")

    plt.legend(loc="upper left")
    plt.grid(True, linestyle=":")
    
    plt.xlabel("time")

    fig = plt.gcf()
    buf = io.BytesIO()
    fig.savefig(buf)
    buf.seek(0)
    img = Image.open(buf)

    plt.clf()

    try:
        #photo_to_send = open('./temp/' + str(message.from_user.id) + '.png', 'rb')
        bot.send_photo(message.from_user.id, img)
        return None
    except Exception as error:
        bot.reply_to(message, str(error))
        return None
    


@bot.message_handler(commands=["get_ip"])
def send_best_set_history_graph(message):
    # message is in the following format:
    # (
    #   command : '/get_ip'
    # )

    if message.from_user.id == 62435438:
        try:
            ip_reply = ip.get()
        except ValueError as e:
            ip_reply = e
        bot.reply_to(message, str(ip_reply))
    else:
        bot.reply_to(message, "You don't have that permission")



@bot.message_handler(commands=["get"])
def send_exc_history_graph(message):
    # message is in the following format:
    # (
    #   command : '/get'
    #   string  : '<exercise_abbreviation>'
    #   integer : <number of sets> (optional)
    # )
    contents = message.text.split(' ')

    if len(contents) == 2:
        amount_of_days = -1
    elif len(contents)== 3:
        try:
            amount_of_days = int(float(contents[2]))
        except:
            bot.reply_to(message, "You have given me something other than a number.\n" +
                "Please give me a number for how many of the past set logs you want to see as a graph or give me nothing to use all logs :)")
            return None
    else:
        bot.reply_to(message, "You did not use that command correctly. Please use the correct format. Use /help to see the correct format for this command.")
        return None
    
    if contents[1] not in list(exercises.keys()):
        bot.reply_to(message, "Sorry, the given exercise is not in my databank :(\n\n"+
            "To view all available exercises, use the /exercises command!")
        return None
    this_exercise = contents[1]
    
    if not pathlib.Path("./user_data/" + str(message.from_user.id) + ".json").is_file():
        bot.reply_to(message, "You have not created a user file yet. Either track a lift or your bodyweight once to create a user file.\n" + 
            "For help with that, use the /help command to see your options :)")
        return None
    
    user_file = open('./user_data/' + str(message.from_user.id) + '.json', 'r')
    user_json = json.load(user_file)
    all_sets = user_json['sets']
    user_file.close()

    if len(list(all_sets.keys())) == 0:
        bot.reply_to(message, "You have not tracked a set yet. To be able to create a graph of your set progress, you need to track a set first.\n" + 
            "For help with that, use the /help command to see your options :)")
        return None
    
    # filter for the specific exercise given

    all_sets_list = [all_sets[x] for x in all_sets.keys()]

    chosen_exc_sets = list(filter((lambda x: x['exercise'] == this_exercise), all_sets_list))

    relevant_timestamps = [x['time'] for x in chosen_exc_sets]
    relevant_timestamps.sort()

    if amount_of_days != -1:
        relevant_timestamps = relevant_timestamps[ - amount_of_days : ]

    relevant_weights = []
    relevant_reps = []
    for this_timestamp in relevant_timestamps:
        this_weight = list(filter((lambda x: x['time'] == this_timestamp), chosen_exc_sets))[0]
        relevant_weights.append(this_weight['weight'])
        relevant_reps.append(this_weight['reps'])

    formatted_timestamps = [ datetime.fromtimestamp(x) for x in relevant_timestamps ]

    reply_text = "Here ist the weight history of this exercise:\n"
    for index, ts in enumerate(formatted_timestamps):
        reply_text += "\n" + str(ts) + ":    " + str(relevant_weights[index]) + " kg    " + str(relevant_reps[index]) + " reps"

    bot.reply_to(message, reply_text)
    return None
    

bot.infinity_polling()