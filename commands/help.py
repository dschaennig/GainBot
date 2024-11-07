# This is the file for the help-command

def help(bot, message):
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