import psutil
import datetime
import time
import pyttsx3
import matplotlib.pyplot as plt
import sqlite3

#Krrish Ashwin Gayash
# App Usage Tracker

# Data base to store usage for each session
conn = sqlite3.connect("App_Usage_Tracker.db")
c = conn.cursor()

def print_data():
    for i in c.fetchall():
        print(i)

def select(table):
    c.execute(f"select * from {table}")

c.execute("create table if not exists apps_usage_tracker(session integer primary key autoincrement , iMessages float, Photos float, iMovie float, PhotoBooth float, GoogleChrome float) ")

# function to kill the applications if user allows
def kill_app(app_name):
    for process in psutil.process_iter(['pid' , 'name' , 'create_time']):
        if process.info['name'] == app_name:
            process.kill()
            engine = pyttsx3.init()
            engine.say("Killing App "+app_name)
            engine.runAndWait()

 # function that uses psutils to get the time each app has been running           
def app_time(app_name):
    flag=False
    for process in psutil.process_iter(['pid' , 'name' , 'create_time']):
        if process.info['name'] == app_name:
            flag = True
            pid = process.info['pid']
            create_time = process.info['create_time']
            #Calculate the time in seconds
            time_seconds = time.time() - create_time
            #Convert the time to human-readable format
            time_duration = (datetime.timedelta(seconds = time_seconds))
            mins = float(time_duration.seconds/60) # converting time to minutes
            return (mins)
    if flag == False:
        return 0

# these are the commonly used apps on my computer    
apps = ['Messages' , 'Photos' , 'iMovie' , 'Photo Booth' , 'Google Chrome']

app_usage = {}

# storing the concurrent time used for each app in a dictionary
for i in apps:
    app_usage[i] = app_time(i)
c.execute(f"insert into apps_usage_tracker(iMessages , Photos , iMovie , PhotoBooth , GoogleChrome) values('{app_usage['Messages']}', '{app_usage['Photos']}', '{app_usage['iMovie']}', '{app_usage['Photo Booth']}', '{app_usage['Google Chrome']}')")
conn.commit()
# entering into the database as well
    
print(app_usage)

a = 0
for i in app_usage:
    if app_usage[i] < 15:
        a = a + 1
# if all apps are being used for less than 15 mins,
if a == 5:
    engine = pyttsx3.init()
    engine.say("Congratulations on keeping your screen time low!")
    engine.runAndWait()
else: # if apps > 15 mins, warn user to take break and offer to kill apps
    engine = pyttsx3.init()
    engine.say("Our notifications show you have spent more than 15 minutes on your computer;please take a break to rest your eyes. Would you like me to shut down your apps?")
    engine.runAndWait()
    au_res = input("Please reply 'y' or 'n' to the preceding notification: ")
    if au_res == "y":
        for i in app_usage:
            if app_usage[i] >= 15:
                kill_app(i)
    else:
        engine = pyttsx3.init()
        engine.say("No problem, but watch your eyes")
        engine.runAndWait()
# show persistant database
c.execute("select *  from apps_usage_tracker")
result = c.fetchall()
print(result)
#Show a bar-plot of current concurrent usage
plt.bar(*zip(*app_usage.items()))
plt.get_current_fig_manager().set_window_title("App_Usage_Tracker")
plt.show()
