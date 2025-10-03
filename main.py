import threading
import time
import pytz
import requests
import openpyxl
from openpyxl.styles import Font
from deep_translator import GoogleTranslator
import telebot
from telebot.types import ReplyKeyboardMarkup, InlineKeyboardMarkup, KeyboardButton, InlineKeyboardButton, ReplyKeyboardRemove
from datetime import datetime, timedelta
from persiantools.jdatetime import JalaliDate
from translate import *
from DDL import *
from DML import *
from DQL import *
from config import *
import logging
logging.basicConfig(filename=r"C:\Users\mrpocker\Documents\lifemate.log", level=logging.INFO)

bot = telebot.TeleBot(token)
open_ai_key = ai_token
active_chats = {}
User_data = {}
user_messages = {}
user_times = {}    
ban_time = {}  
############listener#############
def listener(messages):
    iran_tz = pytz.timezone("Asia/Tehran")
    
    for m in messages:
        try:
            dt_utc = datetime.fromtimestamp(m.date, tz=pytz.UTC)
            dt_iran = dt_utc.astimezone(iran_tz)
            jdate = JalaliDate(dt_iran.date()).strftime('%Y/%m/%d')
            log_str = f"{jdate} -- {dt_iran.strftime('%H:%M:%S')}"
            
            content_type = m.content_type
            if content_type == 'text':
                text = m.text
                print(f"[listener][TEXT] {m.chat.username}--{m.chat.id}-- {log_str} : {text}")
                logging.info(f"[listener][TEXT] {m.chat.username}--{m.chat.id}-- {log_str} : {text}")
            elif content_type == 'photo':
                print(f"[listener][PHOTO] {m.chat.username}--{m.chat.id}-- {log_str} : {texts['pic']} ")
                logging.info(f"[listener][PHOTO] {m.chat.username}--{m.chat.id}-- {log_str} : {texts['pic']} ")
            elif content_type == 'video':
                print(f"[listener][VIDEO] {m.chat.username}--{m.chat.id}-- {log_str} : {texts['video']} ")
                logging.info(f"[listener][VIDEO] {m.chat.username}--{m.chat.id}-- {log_str} : {texts['video']} ")
            elif content_type == 'voice':
                print(f"[listener][VOICE] {m.chat.username}--{m.chat.id}-- {log_str} : {texts['voice']} ")
                logging.info(f"[listener][VOICE] {m.chat.username}--{m.chat.id}-- {log_str} : {texts['voice']} ")
            elif content_type == 'document':
                print(f"[listener][DOCUMENT] {m.chat.username}--{m.chat.id}-- {log_str} : {texts['file']} ({m.document.file_name})")
                logging.info(f"[listener][DOCUMENT] {m.chat.username}--{m.chat.id}-- {log_str} {texts['file']} ({m.document.file_name})")
            else:
                print(f"[listener][OTHER] {m.chat.username}--{m.chat.id}-- {log_str} : {texts['msg_type']} {content_type}")
                logging.info(f"[listener][OTHER] {m.chat.username}--{m.chat.id}-- {log_str} : {texts['msg_type']} {content_type}")

        except Exception as e:
            print(f"[listener][ERROR] {e}")

########################                         PART             ONE            (START AND HELP)            ######################################

@bot.message_handler(commands=['start'])
def all_message_handler(message):
    cid = message.chat.id
    mid = message.message_id
    add_reaction(cid, mid, "👀")
    time.sleep(0.5)

    ref_user_id = None
    if message.text and len(message.text.split()) > 1:
        invite = message.text.split()[1]
        if invite.isdigit():
            ref_user_id = int(invite)
            add_share_person(ref_user_id) 

    if is_user_exists(cid):
        main_start(message)
    else:
        start_message_handler(message) 

def start_message_handler(message):
    cid = message.chat.id
    User_data[cid] = {}
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid,texts['start'],reply_markup=ReplyKeyboardRemove())
    bot.send_message(cid,texts['start1'],reply_markup=ReplyKeyboardRemove())
    bot.register_next_step_handler(message,start2)
def start2(message):
    cid = message.chat.id
    User_data[cid]['name'] = message.text
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid,texts['start22'],reply_markup=ReplyKeyboardRemove())
    bot.register_next_step_handler(message,start3)
def start3(message):
    cid = message.chat.id
    user_name = message.chat.username
    fullname = User_data[cid]['name']

    if not message.text.isdigit():
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['just_number1'])
        bot.register_next_step_handler(message, start3)
        return
    age = int(message.text)
    if age > 120:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['too_old'])
    if age < 8 :
        bot.send_message(cid,texts['correct_age'])
        bot.register_next_step_handler(message, start3)
        return

    User_data[cid]['age'] = age
    insert_data_User(cid, user_name, fullname, None, age, None, None)
    logging.info(f'user added : name: {fullname}, age: {age}')

    User_data.pop(cid)

    main_start(message)

def send_inline_auto(chat_id, text, reply_markup):
    sent_msg = bot.send_message(chat_id, text, reply_markup=reply_markup)
    if chat_id not in user_messages:
        user_messages[chat_id] = []
    user_messages[chat_id].append(sent_msg.message_id)
    threading.Thread(target=_remove_inline_after_delay, args=(chat_id, sent_msg.message_id), daemon=True).start()
    return sent_msg

def _remove_inline_after_delay(chat_id, message_id, delay=3600):
    time.sleep(delay)
    try:
        bot.edit_message_reply_markup(chat_id=chat_id, message_id=message_id, reply_markup=None)
        if chat_id in user_messages and message_id in user_messages[chat_id]:
            user_messages[chat_id].remove(message_id)
    except Exception as e:
        logging.critical(f"[remove_inline] error: {e}")
def escape_keyboard():

    keyboard = ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    keyboard.add(KeyboardButton(texts['escape']))
    return keyboard


def check_escape(message):
    cid = message.chat.id


    if message.text == texts['escape']:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['req_stopped'], reply_markup=ReplyKeyboardRemove())
        main_start(message) 
        return True
    if not valid_date(message.text) and not valid_time(message.text):
        bot.send_message(cid, texts['escape_info'], reply_markup=escape_keyboard())
        return False
    
    return False
def main_start(message):
    cid = message.chat.id
    inline = InlineKeyboardMarkup()
    inline.add(InlineKeyboardButton(texts['btn_goal'],callback_data=texts['goal1']),InlineKeyboardButton(texts['btn_reminder'],callback_data=texts['reminder1']))
    inline.add(InlineKeyboardButton(texts['btn_daily'],callback_data=texts['daily1']),InlineKeyboardButton(texts['btn_motive'],callback_data=texts['motive1']))
    inline.add(InlineKeyboardButton(texts['btn_score'],callback_data=texts['score1']),InlineKeyboardButton(texts['btn_account'],callback_data=texts['account1']))
    inline.add(InlineKeyboardButton(texts['talkai'],callback_data=texts['ai_call']))
    inline.add(InlineKeyboardButton(texts['contact_us'], url="https://t.me/mrpocker"),InlineKeyboardButton(texts['share_us'], callback_data=texts['share_link']))
    bot.send_chat_action(cid, 'typing')
    send_inline_auto(cid,f'{texts['start']}',reply_markup=ReplyKeyboardRemove())
    send_inline_auto(cid,f'{texts['start2']}',reply_markup=inline)

@bot.message_handler(commands=['stop'])
def stop_handler(message):
    return

@bot.message_handler(commands=['help'])
def help_message_handler(message):
    cid = message.chat.id
    mid = message.message_id
    add_reaction(cid,mid,"👀")
    time.sleep(0.5)
    inline = InlineKeyboardMarkup()
    inline.add(InlineKeyboardButton(texts['btn_goal'],callback_data=texts['goal1']),InlineKeyboardButton(texts['btn_reminder'],callback_data=texts['reminder1']))
    inline.add(InlineKeyboardButton(texts['btn_daily'],callback_data=texts['daily1']),InlineKeyboardButton(texts['btn_motive'],callback_data=texts['motive1']))
    inline.add(InlineKeyboardButton(texts['btn_score'],callback_data=texts['score1']),InlineKeyboardButton(texts['btn_account'],callback_data=texts['account1']))
    inline.add(InlineKeyboardButton(texts['talkai'],callback_data=texts['ai_call']))
    inline.add(InlineKeyboardButton(texts['contact_us'], url="https://t.me/mrpocker"),InlineKeyboardButton(texts['share_us'], callback_data=texts['share_link']))
    bot.send_chat_action(cid, 'typing')
    send_inline_auto(cid,text=texts['help'],reply_markup=inline)
########################                         PART             TWO            (MAIN   COMMANDS)           ######################################
########################                         INLINE                           HANDLERS                 ######################################
@bot.message_handler(func= lambda msg : msg.text == texts['btn_goal'])
def Goal1_message_handler(message):
    cid = message.chat.id
    mid = message.message_id
    add_reaction(cid,mid,"👀")
    time.sleep(0.5)
    inline = InlineKeyboardMarkup()
    inline.add(InlineKeyboardButton(texts['goal_add'],callback_data=texts['goal_add1']),InlineKeyboardButton(texts['goal_remove'],callback_data=texts['goal_remove1']))
    inline.add(InlineKeyboardButton(texts['goal_edit'],callback_data=texts['goal_edit1']),InlineKeyboardButton(texts['goal_show'],callback_data=texts['goal_show1']))
    inline.add(InlineKeyboardButton(texts['goal_report'],callback_data=texts['goal_scores']),InlineKeyboardButton(texts['btn_back'],callback_data=texts['back1']))
    bot.send_chat_action(cid, 'typing')
    send_inline_auto(cid,f'{texts['goal']}\n{texts['service']}',reply_markup=inline)

@bot.message_handler(func = lambda msg : msg.text == texts['btn_reminder'])
def Reminder1_message_handler(message):
    cid = message.chat.id
    mid = message.message_id
    add_reaction(cid,mid,"👀")
    time.sleep(0.5)
    inline = InlineKeyboardMarkup()
    inline.add(InlineKeyboardButton(texts['reminder_add'],callback_data=texts['reminder_add1']),InlineKeyboardButton(texts['reminder_remove'],callback_data=texts['reminder_remove1']))
    inline.add(InlineKeyboardButton(texts['reminder_edit'],callback_data=texts['reminder_edit1']),InlineKeyboardButton(texts['reminder_show'],callback_data=texts['reminder_show1']))
    inline.add(InlineKeyboardButton(texts['reminder_report'],callback_data=texts['reminder_scores']),InlineKeyboardButton(texts['btn_back'],callback_data=texts['back1']))
    bot.send_chat_action(cid, 'typing')
    send_inline_auto(cid,f'{texts['reminder']}\n{texts['service']}',reply_markup=inline)

@bot.message_handler(func = lambda msg : msg.text == texts['btn_daily'])
def Daily_plan1_message_handler(message):
    cid = message.chat.id
    mid = message.message_id
    add_reaction(cid,mid,"👀")
    time.sleep(0.5)
    inline = InlineKeyboardMarkup()
    inline.add(InlineKeyboardButton(texts['daily_add'],callback_data=texts['daily_add1']),InlineKeyboardButton(texts['daily_remove'],callback_data=texts['daily_remove1']))
    inline.add(InlineKeyboardButton(texts['daily_edit'],callback_data=texts['daily_edit1']),InlineKeyboardButton(texts['daily_show'],callback_data=texts['daily_show1']))
    inline.add(InlineKeyboardButton(texts['daily_report'],callback_data=texts['daily_scores']),InlineKeyboardButton(texts['btn_back'],callback_data=texts['back1']))
    bot.send_chat_action(cid, 'typing')
    send_inline_auto(cid,f'{texts['daily_plan']}\n{texts['service']}',reply_markup=inline)

@bot.message_handler(func = lambda msg : msg.text == texts['btn_score'])
def Score_Result1_message_handler(message):
    cid = message.chat.id
    mid = message.message_id
    add_reaction(cid,mid,"👀")
    time.sleep(0.5)
    inline = InlineKeyboardMarkup()
    inline.add(InlineKeyboardButton(texts['score_goal'],callback_data=texts['goal_scores']),InlineKeyboardButton(texts['score_reminder'],callback_data=texts['reminder_scores']),InlineKeyboardButton(texts['btn_back'],callback_data=texts['back1']))
    inline.add(InlineKeyboardButton(texts['all_score'],callback_data=texts['all_scores'])),
    bot.send_chat_action(cid, 'typing')
    send_inline_auto(cid,f'{texts['score']}\n{texts['service']}',reply_markup=inline)

@bot.message_handler(func = lambda msg : msg.text == texts['btn_motive'])
def Motive_Messages1_message_handler(message):
    cid = message.chat.id
    inline = InlineKeyboardMarkup()
    inline.add(InlineKeyboardButton(texts['motive_activate'],callback_data=texts['motive_activate1']),InlineKeyboardButton(texts['motive_deactivate'],callback_data=texts['motive_deactivate1']))
    inline.add(InlineKeyboardButton(texts['motive_edit'],callback_data=texts['edit_send_time1']),InlineKeyboardButton(texts['btn_back'],callback_data=texts['back1']))
    bot.send_chat_action(cid, 'typing')
    send_inline_auto(cid,f'{texts['motive']}\n{texts['service']}',reply_markup=inline)

@bot.message_handler(func = lambda msg : msg.text == texts['btn_account'])
def Manange_Account1_message_handler(message):
    cid = message.chat.id
    mid = message.message_id
    add_reaction(cid,mid,"👀")
    time.sleep(0.5)
    inline = InlineKeyboardMarkup()
    inline.add(InlineKeyboardButton(texts['account_add'],callback_data=texts['add_info1']),InlineKeyboardButton(texts['account_show'],callback_data=texts['show_info1']))
    inline.add(InlineKeyboardButton(texts['account_edit'],callback_data=texts['edit_info1']),InlineKeyboardButton(texts['account_remove'],callback_data=texts['remove_info1']))
    inline.add(InlineKeyboardButton(texts['btn_back'],callback_data=texts['back1']))
    bot.send_chat_action(cid, 'typing')
    send_inline_auto(cid,f'{texts['account']}\n{texts['service']}',reply_markup=inline)

@bot.message_handler(func = lambda msg : msg.text == texts['btn_back'])
def Back_message_handler(message):
    cid = message.chat.id
    mid = message.message_id
    add_reaction(cid,mid,"👀")
    time.sleep(0.5)
    inline = InlineKeyboardMarkup()
    inline.add(InlineKeyboardButton(texts['btn_goal'],callback_data=texts['goal1']),InlineKeyboardButton(texts['btn_reminder'],callback_data=texts['reminder1']))
    inline.add(InlineKeyboardButton(texts['btn_daily'],callback_data=texts['daily1']),InlineKeyboardButton(texts['btn_motive'],callback_data=texts['motive1']))
    inline.add(InlineKeyboardButton(texts['btn_score'],callback_data=texts['score1']),InlineKeyboardButton(texts['btn_account'],callback_data=texts['account1']))
    inline.add(InlineKeyboardButton(texts['talkai'],callback_data=texts['ai_call']))
    inline.add(InlineKeyboardButton(texts['contact_us'], url="https://t.me/mrpocker"),InlineKeyboardButton(texts['share_us'], callback_data=texts['share_link']))
    bot.send_chat_action(cid, 'typing')
    send_inline_auto(cid,f'{texts['callback_back1']}\n{texts['service']}',reply_markup=inline)

@bot.message_handler(func= lambda msg : msg.text == texts['btn_stop'])
def stop_handler(message):
    cid = message.chat.id
    mid = message.message_id
    add_reaction(cid,mid,"👀")    
    time.sleep(0.5)
    bot.send_chat_action(cid, 'typing')
    send_inline_auto(cid,texts['backing'],reply_markup=ReplyKeyboardRemove())
    Daily_plan1_message_handler(message)
#                          SHOWS HANDLERS                         #
@bot.message_handler(func=lambda msg: msg.text == texts['goal_show'])
def show_goal(message):
    cid = message.chat.id
    goals = show_all_Goal(cid,"ACTIVE") 
    if goals:
        all_text = ''
        for goal in goals:
            goal_id = goal[0]
            title = goal[1]
            text_goal = goal[2]
            aim_date = goal[3]
            shamsi = JalaliDate(aim_date).strftime("%Y/%m/%d")
            all_text += (
            f"{texts['id']}: {goal_id}\n"
            f"{texts['title']}: {title}\n"
            f"{texts['goal_desc']}: {text_goal}\n"
            f"{texts['date']}: {shamsi}\n"
            "-------------\n"
                            )
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid,texts['goal_show_msg'])
        bot.send_message(cid, all_text)
        return True
    else:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['no_goal'])
def show_id_reminder_goal(message, goal_id):
    cid = message.chat.id
    reminds = show_reminder_from_goal_id(cid, goal_id, True, False)
    if reminds:
        return reminds[0][0] 
    return False
def show_id_reminder_daily(message,daily_id):
    cid = message.chat.id
    dailys = show_reminder_from_daily_id(cid,daily_id,False,True)
    if dailys:
        return dailys[0][0]



def show_reminder(message):
    cid = message.chat.id
    reminders = show_all_Reminder(cid,False,False,"ACTIVE")
    if reminders:
        all_text = ''
        for reminder in reminders:
            reminder_id = reminder[0]
            remi_title = reminder[1]
            remi_time = reminder[2]
            remi_date = reminder[3]
            shamsi = JalaliDate(remi_date).strftime("%Y/%m/%d")
            all_text += (
                f"{texts['id']}: {reminder_id}\n"
                f"{texts['reminder_title']}: {remi_title}\n"
                f"{texts['reminder_date']}: {shamsi}\n"
                f"{texts['reminder_time']}: {remi_time}\n"
                "-------------\n"
            )
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['reminder_show_msg'])
        bot.send_message(cid, all_text)
    else:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['no_reminder'])

def show_daily_plan(message):
    cid = message.chat.id
    tasks = show_all_Daily_plan(cid, "ACTIVE")

    if not tasks:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['no_daily_task'])
        return False

    all_text = ''
    for task in tasks:
        task_id = task[0]
        task_text = task[1]
        plan_time = task[2] 

        all_text += (
            f"{texts['id']}: {task_id}\n"
            f"{texts['title']}: {task_text}\n"
            f"{texts['zaman']}: {plan_time}\n"  
            "-------------\n"
        )

    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, texts['daily_show_msg'])
    bot.send_message(cid, all_text)
    return True


    
def show_user_data1(message):
    cid = message.chat.id
    data = show_user_data(cid)

    if not data: 
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['nothing'])
        return False

    fields = [
        data[0] if len(data) > 0 and data[0] is not None else texts['nothing'],
        data[1] if len(data) > 1 and data[1] is not None else texts['nothing'],
        data[2] if len(data) > 2 and data[2] is not None else texts['nothing'],
        data[3] if len(data) > 3 and data[3] is not None else texts['nothing'],
        data[4] if len(data) > 4 and data[4] is not None else texts['nothing'],
        data[5] if len(data) > 5 and data[5] is not None else texts['nothing'],
        data[6] if len(data) > 6 and data[6] is not None else texts['nothing'],
        data[7] if len(data) > 7 and data[7] is not None else texts['nothing'],
        data[8] if len(data) > 8 and data[8] is not None else texts['nothing'],
        data[9] if len(data) > 9 and data[9] is not None else texts['nothing']
    ]

    if fields[7] == "BEGINNER":
        fields_main = texts['beg']
    elif fields[7] == "INTERMEDIATE":
        fields_main = texts['interm']
    elif fields[7] == "PROFESSIONAL":
        fields_main = texts['pro']
    else:
        fields_main = texts['nothing']

    try:
        gregorian_date = fields[9]
        jalali_date = JalaliDate(gregorian_date)
        date_str = str(jalali_date)
    except:
        date_str = texts['nothing']

    all_text = (
        f"{texts['username']}: {fields[0]}\n"
        f"{texts['name']} : {fields[1]}\n"
        f"{texts['gender']} : {fields[2]}\n"
        f"{texts['age']}: {fields[3]}\n"
        f"{texts['number']}: {fields[4]}\n"
        f"{texts['city']}: {fields[5]}\n"
        f"{texts['last_score']}: {fields[6]}\n"
        f"{texts['level']}: {fields_main}\n"
        f'{texts['your_share']} : {fields[8]}\n'
        f"{texts['lastupdate']}: {date_str}\n"
    )

    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, texts['data'])
    bot.send_message(cid, all_text)
    return True


#                         GOAL ADD HANDLERS                         #
def add_goal_register(message):
        cid = message.chat.id
        User_data[cid]['title'] = message.text.strip()
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['goal_ask_description'])
        bot.register_next_step_handler_by_chat_id(cid, desc_goal_register)

def desc_goal_register(message):
    cid = message.chat.id
    User_data[cid]['desc'] = message.text.strip()
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, texts['goal_ask_deadline'])
    bot.register_next_step_handler_by_chat_id(cid, save_goal_deadline)

def save_goal_deadline(message):
    cid = message.chat.id
    escape_keyboard()
    if check_escape(message):
        return
    deadline = message.text.strip()
    try:
        year, month, day = map(int, deadline.split('/'))
    except:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['correct']) 
        bot.register_next_step_handler_by_chat_id(cid, save_goal_deadline)
        return 

    if not valid_date(deadline):
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['future']) 
        bot.register_next_step_handler_by_chat_id(cid, save_goal_deadline)
        return 

    greg_date = JalaliDate(year, month, day).to_gregorian()
    User_data[cid]['time'] = str(greg_date)

    title = User_data[cid]['title']
    description = User_data[cid]['desc']

    goal_id = insert_data_Goal(cid, title, description, str(greg_date))
    if goal_id:
        remi_time = '07:00:00'
        insert_data_Reminder(
            cid, title, remi_time, str(greg_date), goal_id, None,
            is_daily=False, is_goal=True
        )

        bot.send_chat_action(cid, 'typing')
        bot.send_message(
            cid,
            f"{texts['goal_saved']}\n"
            f"{texts['unvan']}: {title}\n"
            f"{texts['desc']}: {description}\n"
            f"{texts['mohlat']}: {deadline}\n"
            f"{texts['your_goal_id']}: {goal_id}",reply_markup=ReplyKeyboardRemove()
        )
    else:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['error'])

    User_data.pop(cid, None)



def _to_jalali_str(greg_date):
    try:
        if isinstance(greg_date, datetime.date):
            g = greg_date
        elif isinstance(greg_date, str):
            y, m, d = map(int, greg_date.split("-"))
            g = datetime.date(y, m, d)
        else:
            return str(greg_date)
        return JalaliDate(g).strftime('%Y/%m/%d')
    except Exception:
        return str(greg_date)



def valid_date(date_text):
    try:
        parts = date_text.split('/')
        if len(parts) != 3:
            return False

        year, month_str, day_str = parts

        if len(month_str) != 2 or len(day_str) != 2:
            return False

        year, month, day = int(year), int(month_str), int(day_str)

        greg_date = JalaliDate(year, month, day).to_gregorian()
        input_date = datetime(greg_date.year, greg_date.month, greg_date.day).date()
        today = datetime.today().date()

        return input_date >= today

    except:
        return False


def valid_time(time_text):
    try:
        hour, minute = time_text.split(':')
        hour = int(hour)
        minute = int(minute)
        if 0 <= hour < 24 and 0 <= minute < 60:
            return True
        return False
    except:
        return False
#                         GOAL REMOVE HANDLERS                         #
def goal_remove_1(message):
    cid = message.chat.id
    text = message.text.strip()
    if not text.isdigit():
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid,texts['just_number'])
        bot.register_next_step_handler(message, goal_remove_1)
        return
    goal_id = int(text)
    goals = show_all_Goal_id(cid,'ACTIVE') 
    if goal_id not in goals:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid,texts['ajab'])
        bot.register_next_step_handler(message, goal_remove_1)
        return
    User_data[cid]['selected_goal'] = text
    goal_id = User_data[cid]['selected_goal']
    remi_id = show_id_reminder_goal(message,goal_id)
    update_data_Goal(goal_id,None,None,'DELETED',None)
    logging.info(f'goal deleted : {goal_id}')
    update_data_Reminder(remi_id,None,'DELETED',None,None,None,None,None,None,None)
    logging.info(f'reminder removed : {remi_id}')
    User_data.pop(cid)
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid,texts['goal_removed'])
def goal_remove_loop(message):
    cid = message.chat.id
    user_input = message.text.strip()
    goals = show_all_Goal(cid, "ACTIVE")
    valid_ids = [str(goal[0]) for goal in goals] if goals else []

    if user_input in valid_ids:   
        goal_remove_1(message)    
    else:                         
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['no_goal1'])
        bot.register_next_step_handler(message, goal_remove_loop)
#                         GOAL EDIT HANDLERS                         #
def edit_goal(message):
    cid = message.chat.id
    text = message.text.strip()
    if not text.isdigit():
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid,texts['just_number'])
        bot.register_next_step_handler(message, edit_goal)
        return
    goal_id = int(text)
    goals = show_all_Goal_id(cid,'ACTIVE') 
    if goal_id not in goals:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid,texts['ajab'])
        bot.register_next_step_handler(message, edit_goal)
        return

    User_data[cid]['id'] = goal_id
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, texts['goal_ask_title'])
    bot.register_next_step_handler(message, edit_goal_title)
def edit_goal_title(message):
    cid = message.chat.id
    User_data[cid]['new_title'] = message.textپ
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid,texts['goal_ask_description'])
    bot.register_next_step_handler(message,edit_goal_desc)
def edit_goal_desc(message):
    cid = message.chat.id
    User_data[cid]['new_desc'] = message.text
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid,texts['goal_ask_deadline'])
    bot.register_next_step_handler(message,edit_goal_time)
def edit_goal_time(message):
    cid = message.chat.id
    escape_keyboard()
    if check_escape(message):
        return
    deadline = message.text.strip()
    try:
        year, month, day = map(int, deadline.split('/'))
    except:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['correct'])
        bot.register_next_step_handler_by_chat_id(cid, edit_goal_time)
        return
    
    if not valid_date(deadline):
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['future']) 
        bot.register_next_step_handler_by_chat_id(cid, edit_goal_time)
        return

    shamsi = JalaliDate(year, month, day)
    miladi = shamsi.to_gregorian()
    show = JalaliDate(shamsi).strftime("%Y/%m/%d")
    User_data[cid]['time'] = str(miladi)
    title = User_data[cid]['new_title']
    description = User_data[cid]['new_desc']
    time = User_data[cid]['time']
    text = f"{texts['unvan']} = {title}\n{texts['desc']} = {description}\n{texts['mohlat']} = {show}"
    goal_id = User_data[cid]['id']
    remi_time = '07:00:00'
    remi_id = show_id_reminder_goal(message, goal_id)

    update_data_Goal(goal_id, title, description, 'ACTIVE', aim_date=miladi)
    update_data_Reminder(remi_id, miladi, 'ACTIVE', goal_id, None, title, remi_time)

    logging.info(f'goal updated: goal_id: {goal_id}, title: {title}, desc: {description}, goal_deadline: {miladi}')
    logging.info(f'reminder updated: reminder_id: {remi_id}, title: {title}, remi_time: {remi_time}, reminder_date: {miladi}')
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, text,reply_markup=ReplyKeyboardRemove())

    bot.send_message(cid, texts['goal_edited'])
    User_data.pop(cid, None)
#                         REMINDER ADD HANDLERS                         #
def handler_reminder1(message):
    cid = message.chat.id
    User_data[cid]['title'] = message.text.strip()
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, texts['reminder_ask_date'])
    bot.register_next_step_handler_by_chat_id(cid, reminder_date)


def reminder_date(message):
    cid = message.chat.id
    escape_keyboard()
    if check_escape(message):
        return
    date = message.text.strip()

    try:
        year, month, day = map(int, date.split('/'))
    except:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['correct']) 
        bot.register_next_step_handler_by_chat_id(cid, reminder_date)
        return

    if not valid_date(date):
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['future']) 
        bot.register_next_step_handler_by_chat_id(cid, reminder_date)
        return

    try:
        greg_date = JalaliDate(year, month, day).to_gregorian()
        date_miladi = str(greg_date)
    except Exception:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['correct'])
        bot.register_next_step_handler_by_chat_id(cid, reminder_date)
        return

    User_data[cid]['date'] = date_miladi
    User_data[cid]['date_shamsi'] = date
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, texts['reminder_ask_time'])
    bot.register_next_step_handler_by_chat_id(cid, reminder_time)


def reminder_time(message):
    cid = message.chat.id
    escape_keyboard()
    if check_escape(message):
        return
    time_text = message.text.strip()

    if not valid_time(time_text):
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['correct_time']) 
        bot.register_next_step_handler_by_chat_id(cid, reminder_time)
        return

    date_shamsi = User_data[cid].get('date_shamsi')
    if not date_shamsi or not valid_date(date_shamsi):
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['future'])  
        bot.register_next_step_handler_by_chat_id(cid, reminder_date)
        return

    User_data[cid]['time'] = time_text
    title = User_data[cid]['title']
    date_miladi = User_data[cid]['date']

    reminder_id = insert_data_Reminder(cid,title,time_text,date_miladi,goal_id=None,daily_id=None,is_daily=False,is_goal=False)

    logging.info(f'reminder added: id: {cid}, title: {title}, reminder_time: {time_text}, reminder_date: {date_miladi}')

    text = f"{texts['unvan']} = {title}\n{texts['zaman']} = {time_text}\n{texts['tarikh']} = {date_shamsi}"
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, text)
    bot.send_message(cid, f"{texts['reminder_saved']}\n{texts['your_reminder_id']} {reminder_id}",reply_markup=ReplyKeyboardRemove())

    User_data.pop(cid, None)



#                         REMINDER REMOVE HANDLERS                         #
def remove_reminder1(message):
    cid = message.chat.id
    text = message.text.strip()
    if not text.isdigit():
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid,texts['just_number'])
        bot.register_next_step_handler(message, remove_reminder1)
        return
    rems_id = int(text)
    rems = show_all_reminder_id(cid,'ACTIVE') 
    if rems_id not in rems:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid,texts['ajab'])
        bot.register_next_step_handler(message, remove_reminder1)
        return
    User_data[cid]['id'] = message.text
    id = User_data[cid]['id']
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid,texts['reminder_removed'])
    update_data_Reminder(id,None,'DELETED',None,None,None,None,None,None,None)
    logging.info(f'reminder removed : {id}')
    User_data.pop(cid)
#                         REMINDER EDIT HANDLERS                         #
def edit_reminder1(message):
    cid = message.chat.id
    text = message.text.strip()
    if not text.isdigit():
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid,texts['just_number'])
        bot.register_next_step_handler(message, edit_reminder1)
        return
    rems_id = int(text)
    rems = show_all_reminder_id(cid,'ACTIVE') 
    if rems_id not in rems:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid,texts['ajab'])
        bot.register_next_step_handler(message, edit_reminder1)
        return
    User_data[cid]['id'] = message.text
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid,texts['reminder_ask_title1'])
    bot.register_next_step_handler(message,edit_reminder2)
def edit_reminder2(message):
    cid = message.chat.id
    User_data[cid]['new_title'] = message.text
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid,texts['reminder_ask_date'])
    bot.register_next_step_handler(message,edit_reminder3)
def edit_reminder3(message):
    cid = message.chat.id
    User_data[cid]['new_date'] = message.text
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid,texts['reminder_ask_time'])
    bot.register_next_step_handler(message,edit_reminder4)
def edit_reminder4(message):
    cid = message.chat.id
    date = message.text
    if not valid_date:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['false'])
        bot.register_next_step_handler(message, edit_reminder4)
        return
    User_data[cid]['new_time'] = date
    id = User_data[cid]['id']
    new_title = User_data[cid]['new_title']
    new_date = User_data[cid]['new_date']
    new_time = User_data[cid]['new_time']
    parts = new_date.split('-')
    year = int(parts[0])
    month = int(parts[1])
    day = int(parts[2])
    shamsi = JalaliDate(year,month,day)
    miladi = shamsi.to_gregorian()
    update_data_Reminder(id,miladi,'ACTIVE',None,None,new_title,new_time)
    logging.info(f'reminder updated :'
                    f'id : {id}'
                    f'title : {new_title}'
                    f'remi_time : {new_time}'
                    f'reminder_date : {miladi}')
    User_data.pop(cid)
    text = f"{texts['unvan']} = {new_title}\n{texts['zaman']} = {new_time}\n{texts['tarikh']} = {new_date}"
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid,f'{texts['reminder_edited']}:\n {text}',reply_markup=ReplyKeyboardRemove())
#                         DAILYPLAN ADD HANDLERS                         #
def save_daily(message):
    cid = message.chat.id
    if message.text == texts['btn_stop']:
        tasks = User_data[cid].get('daily_tasks', [])
        if not tasks:
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid, texts['notask'])
            stop_handler(message)
        else:
            msg = ""
            today_str = JalaliDate.today().to_gregorian().strftime("%Y-%m-%d")
            for i, task in enumerate(tasks, 1):
                daily_id = insert_data_daily_plan(cid, task['task'], task['time'])
                logging.info(f'daily work added:'
                             f'user_id ={cid}'
                             f'title = {task['task']}'
                             f'time : {task['time']}')

                insert_data_Reminder(cid, task['task'], task['time'], today_str, None, daily_id, True, False)
                logging.info(f'reminder added :'
                             f'user_id : {cid}'
                             f'title : {task['task']}'
                             f'remi_date : {task['time']}'
                             f'reminder_time : {today_str}')

                msg += f"{i}. [ID {daily_id}] {task['task']} ⏰ {task['time']}\n"
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid, msg)
            bot.send_message(cid, texts['daily_task_saved'],reply_markup=ReplyKeyboardRemove())
            Back_message_handler(message)
        User_data.pop(cid, None)
        return
    User_data[cid]['current_task'] = message.text
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, texts['daily_ask_time'])
    bot.register_next_step_handler(message, save_daily_time)

def save_daily_time(message):
    cid = message.chat.id
    time_text = message.text.strip()

    if not valid_time(time_text):
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['correct_time'])  
        bot.register_next_step_handler(message, save_daily_time)  
        return  

    task_text = User_data[cid].pop('current_task')
    User_data[cid].setdefault('daily_tasks', []).append({'task': task_text, 'time': time_text})
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, texts['next_task'])
    bot.register_next_step_handler(message, save_daily)


#                         DAILYPLAN EDIT HANDLERS                         #
def edit_title_daily(message):
    cid = message.chat.id
    text = message.text.strip()
    if not text.isdigit():
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid,texts['just_number'])
        bot.register_next_step_handler(message,edit_title_daily )
        return
    dailys_id = int(text)
    dailys = show_all_daily_id(cid,'ACTIVE') 
    if dailys_id not in dailys:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid,texts['ajab'])
        bot.register_next_step_handler(message, edit_title_daily)
        return
    User_data[cid]['id'] = message.text
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, texts['daily_title_edit'])
    bot.register_next_step_handler(message, edit_time_daily)

def edit_time_daily(message):
    cid = message.chat.id
    escape_keyboard()
    if check_escape(message):
        return
    time_text = message.text.strip()

    if not valid_time(time_text):
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['correct_time']) 
        bot.register_next_step_handler_by_chat_id(cid, edit_time_daily)
        return

    User_data[cid]['title'] = time_text
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, texts['daily_time_edit'])
    bot.register_next_step_handler_by_chat_id(cid, edit_save_daily)


def edit_save_daily(message):
    cid = message.chat.id
    time = User_data[cid]['time'] = message.text
    title = User_data[cid]['title']
    id = User_data[cid]['id']
    remi_id = show_id_reminder_daily(message, id)
    print(remi_id)
    today_str = JalaliDate.today().to_gregorian().strftime("%Y-%m-%d")
    update_data_DailyPlan(id, time, title)
    logging.info(f'daily plan updated:'
                 f'id : {id}'
                 f'title : {title}'
                 f'time : {time}')
    update_data_Reminder(remi_id, today_str, None, id, title, time)
    logging.info(f'reminder updated :'
                    f'id : {remi_id}'
                    f'title : {title}'
                    f'remi_time : {time}'
                    f'reminder_date : {today_str}')
    User_data.pop(cid)
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, texts['daily_edit_saved'],reply_markup=ReplyKeyboardRemove())
#                         DAILYPLAN REMOVE HANDLERS                         #
def remove_daily(message):
    cid = message.chat.id
    text = message.text.strip()
    if not text.isdigit():
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid,texts['just_number'])
        bot.register_next_step_handler(message,remove_daily )
        return
    dailys_id = int(text)
    dailys = show_all_daily_id(cid,'ACTIVE') 
    if dailys_id not in dailys:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid,texts['ajab'])
        bot.register_next_step_handler(message, remove_daily)
        return
    User_data[cid]['id'] = message.text
    id = User_data[cid]['id']
    update_data_DailyPlan(id,None,None,'DELETED',None)
    logging.info(f'daily plan removed : {id}')
    remi_id = show_id_reminder_daily(message,id)
    update_data_Reminder(remi_id,None,'DELETED',None,None,None,None,None,None,None)
    logging.info(f'reminder removed : {remi_id}')
    User_data.pop(cid)
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid,texts['daily_removed'])
#                        MOTIVE ACTIVATE HANDLERS                         # 
def save_motive_time(message):
    cid = message.chat.id
    escape_keyboard()
    if check_escape(message):
        return
    send_time_str = message.text.strip()
    if not valid_time(send_time_str):
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['correct_time'])
        bot.register_next_step_handler_by_chat_id(cid, save_motive_time)
        return
    try:
        insert_to_motive(cid, send_time_str)
        logging.info(f'Motive service activated for user {cid} at {send_time_str}')
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['motive_activate_msg'],reply_markup=ReplyKeyboardRemove())
    except Exception as e:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['khata'])
        logging.critical(f"{texts['error']} as {e}")
    finally:
            User_data.pop(cid)

#                        MOTIVE EDIT HANDLERS                              #
def edit_motive(message):
    cid = message.chat.id
    escape_keyboard()
    if check_escape(message):
        return
    time_text = message.text.strip()

    if not valid_time(time_text):
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['correct_time'])
        bot.register_next_step_handler_by_chat_id(cid, edit_motive)
        return
    User_data[cid]['time'] = time_text
    update_motive(cid, time_text)
    logging.info(f'Motive time updated to {time_text} for user {cid}')
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, texts['motive_service_text'],reply_markup=ReplyKeyboardRemove())
    User_data.pop(cid)

#                        USER ADD HANDLERS                              #
def edit_user_data(message):
    cid = message.chat.id
    if message.text == texts['no']:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid,texts['backing'],reply_markup=ReplyKeyboardRemove())
        Back_message_handler(message)
    elif message.text == texts['yes']:
        inline = InlineKeyboardMarkup()
        inline.add(InlineKeyboardButton(texts['number'],callback_data=texts['number']),InlineKeyboardButton(texts['city'],callback_data=texts['city']))
        inline.add(InlineKeyboardButton(texts['gender'],callback_data=texts['gender']))
        bot.send_chat_action(cid, 'typing')
        send_inline_auto(cid,texts['what'],reply_markup=inline)

def edit_user_data1(message):
    cid = message.chat.id
    if message.text == texts['no']:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid,texts['backing'],reply_markup=ReplyKeyboardRemove())
        Back_message_handler(message)
    elif message.text == texts['yes']:
        inline = InlineKeyboardMarkup()
        inline.add(InlineKeyboardButton(texts['gender'],callback_data=texts['gender_edit']),InlineKeyboardButton(texts['city'],callback_data=texts['city_edit']))
        inline.add(InlineKeyboardButton(texts['name'],callback_data=texts['name_edit']),InlineKeyboardButton(texts['username'],callback_data=texts['username_edit']))
        inline.add(InlineKeyboardButton(texts['edit_age'],callback_data=texts['edit_age']),InlineKeyboardButton(texts['edit_number'],callback_data=texts['edit_number']))
        bot.send_chat_action(cid, 'typing')
        send_inline_auto(cid,texts['what_edit'],reply_markup=inline)
        bot.send_message(cid,texts['service'],reply_markup=ReplyKeyboardRemove())
def remove_user_data(message):
    cid = message.chat.id
    if message.text == texts['no']:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid,texts['backing'],reply_markup=ReplyKeyboardRemove())
        Back_message_handler(message)
    elif message.text == texts['yes']:
        inline = InlineKeyboardMarkup()
        inline.add(InlineKeyboardButton(texts['gender'],callback_data=texts['gender_remove']),InlineKeyboardButton(texts['city'],callback_data=texts['city_remove']))
        inline.add(InlineKeyboardButton(texts['name'],callback_data=texts['name_remove']),InlineKeyboardButton(texts['username'],callback_data=texts['username_remove']))
        inline.add(InlineKeyboardButton(texts['age'],callback_data=texts['age_remove']),InlineKeyboardButton(texts['number'],callback_data=texts['number_remove']))
        bot.send_chat_action(cid, 'typing')
        send_inline_auto(cid,texts['what_remove'],reply_markup=inline)
        bot.send_message(cid,texts['service'],reply_markup=ReplyKeyboardRemove())

def set_city(message):
    cid = message.chat.id
    city_input = message.text.strip()

    try:
        int(city_input)  
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid,texts['just_city'])
        bot.register_next_step_handler(message, set_city)
        return
    except ValueError:
        pass  

    User_data[cid]['city'] = city_input
    update_user_data(cid, None, None, None, None, None, city_input, None)
    logging.info(f'user data added: city : {city_input}')
    User_data.pop(cid)
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, texts['added'], reply_markup=ReplyKeyboardRemove())


@bot.message_handler(content_types=['contact'])
def set_number(message):
    cid = message.chat.id
    if message.contact and cid == message.contact.user_id:
        User_data[cid]['contact'] = message.contact.phone_number
        number = User_data[cid]['contact']
        update_user_data(cid, None, None, None, number, None, None, None)
        logging.info(f'user data added: contact : {number}')
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['added'], reply_markup=ReplyKeyboardRemove())
        User_data.pop(cid)
    else:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['wrong'], reply_markup=ReplyKeyboardRemove())
        bot.register_next_step_handler(message, set_number)


def set_gender(message):
    cid = message.chat.id
    gender_input = message.text.strip()
    if gender_input == texts['man']:
        gender = 'MALE'
    elif gender_input == texts['woman']:
        gender = 'FEMALE'
    else:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['wrong1'])
        bot.register_next_step_handler(message, set_gender)
        return

    User_data[cid]['gender'] = gender
    update_user_data(cid, None, None, None, None, gender, None, None)
    logging.info(f'user data added: gender : {gender}')
    User_data.pop(cid)
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, texts['added'], reply_markup=ReplyKeyboardRemove())
#           EDIT STEP HANDLERS           #
def edit_city(message):
    cid = message.chat.id
    city_input = message.text.strip()
    if not city_input.replace(" ", "").isalpha():
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['just_city'])
        bot.register_next_step_handler(message, edit_city)
        return

    User_data[cid]['city'] = city_input
    update_user_data(cid, None, None, None, None, None, city_input, None)
    logging.info(f'user data updated: city : {city_input}')
    User_data.pop(cid)
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, texts['edited'], reply_markup=ReplyKeyboardRemove())


def edit_name(message):
    cid = message.chat.id
    name_input = message.text.strip()
    if not all(c.isalpha() or c.isspace() for c in name_input):
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['just_name'])
        bot.register_next_step_handler(message, edit_name)
        return

    User_data[cid]['name'] = name_input
    update_user_data(cid, name_input, None, None, None, None, None, None)
    logging.info(f'user data updated: name : {name_input}')
    User_data.pop(cid)
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, texts['edited'], reply_markup=ReplyKeyboardRemove())

def edit_age(message):
    cid = message.chat.id
    age_input = message.text.strip()
    if not age_input.isdigit():
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['just_number1'])
        bot.register_next_step_handler(message, edit_age)
        return

    age = int(age_input)
    if age < 1 or age > 120:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['too_old'])
        bot.register_next_step_handler(message, edit_age)
        return

    User_data[cid]['new_age'] = age
    update_user_data(cid, None, None, age, None, None, None, None)
    logging.info(f'user data updated: age : {age}')
    User_data.pop(cid)
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, texts['edited'], reply_markup=ReplyKeyboardRemove())


def edit_gender(message):
    cid = message.chat.id
    gender_input = message.text.strip()
    if gender_input == texts['man']:
        gender = 'MALE'
    elif gender_input == texts['woman']:
        gender = 'FEMALE'
    else:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['wrong1'])
        bot.register_next_step_handler(message, edit_gender)
        return

    User_data[cid]['gender'] = gender
    update_user_data(cid, None, None, None, None, gender, None, None)
    logging.info(f'user data updated: gender : {gender}')
    User_data.pop(cid)
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, texts['edited'], reply_markup=ReplyKeyboardRemove())

@bot.message_handler(content_types=['contact'])
def edit_number(message):
    cid = message.chat.id
    if message.contact and cid == message.contact.user_id:
        number = message.contact.phone_number

        old_number = User_data.get(cid, {}).get('contact')
        if old_number == number:
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid, texts['no_change_no'], reply_markup=ReplyKeyboardRemove())
            ask_user_number(message)
            return

        User_data[cid]['contact'] = number
        update_user_data(cid, None, None, None, number, None, None, None)
        logging.info(f'user data updated: contact : {number}')
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['edited'], reply_markup=ReplyKeyboardRemove())
        User_data.pop(cid)
    else:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['just_dokme'])
        ask_user_number(message)

def ask_user_number(message):
    cid = message.chat.id
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    button_request = KeyboardButton(texts['set_contact'], request_contact=True)
    keyboard.add(button_request)
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, texts['ask_edit_no'], reply_markup=keyboard)

#                   REMIND MAIN PART                    #
def stop_reminder(message, rid):
    handle_stop(message, rid, 'REMINDER')

def stop_daily(message, rid):
    handle_stop(message, rid, 'DAILY')

def stop_goal(message, rid):
    handle_stop(message, rid, 'GOAL')


def handle_stop(message, rid, reminder_type):
    cid = message.chat.id
    if message.text == texts['yes']:
        inline15 = InlineKeyboardMarkup()
        inline15 = InlineKeyboardMarkup()
        inline15.add(InlineKeyboardButton("1", callback_data=f"score_1_{rid}_{reminder_type}"),InlineKeyboardButton("2", callback_data=f"score_2_{rid}_{reminder_type}"),InlineKeyboardButton("3", callback_data=f"score_3_{rid}_{reminder_type}"))
        inline15.add(InlineKeyboardButton("4", callback_data=f"score_4_{rid}_{reminder_type}"),InlineKeyboardButton("5", callback_data=f"score_5_{rid}_{reminder_type}"),InlineKeyboardButton("6", callback_data=f"score_6_{rid}_{reminder_type}"))
        inline15.add(InlineKeyboardButton("7", callback_data=f"score_7_{rid}_{reminder_type}"),InlineKeyboardButton("8", callback_data=f"score_8_{rid}_{reminder_type}"),InlineKeyboardButton("9", callback_data=f"score_9_{rid}_{reminder_type}"))
        inline15.add(InlineKeyboardButton("10", callback_data=f"score_10_{rid}_{reminder_type}"))
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['why_button'], reply_markup=ReplyKeyboardRemove())
        send_inline_auto(cid, texts['happy'], reply_markup=inline15)
    elif message.text == texts['no']:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['undone'], reply_markup=ReplyKeyboardRemove())
        if reminder_type == 'REMINDER':
            update_data_Reminder(rid,None,"DONE",None,None,None,None,None,None)
            insert_score_log(cid, None, rid, None, 0, -5, 0, False, True, False,'DONE')
        elif reminder_type == 'DAILY':
            daily_id = get_daily_id(rid)
            update_data_DailyPlan(daily_id,None,None,"ACTIVE")
            insert_score_log(cid, None, None, rid, 0, 0, -5, False, False, True,'DONE')
        elif reminder_type == 'GOAL':
            goal_id = get_goal_id(rid)
            update_data_Goal(goal_id,None,None,"DONE",None)
            insert_score_log(cid, rid, None, None, -5, 0, 0, True, False, False,'DONE')
    else:
        bot.send_chat_action(cid, 'typing')
        bot.send_message(cid, texts['use_button'], reply_markup=ReplyKeyboardRemove())
        handle_stop(message, rid, reminder_type)
#                    SCORES HANDLERS                     #
def score_goal_handler(message):
    cid = message.chat.id
    way = message.text
    if way == texts['excel']:
        export_goals_to_excel(cid,f'{cid}_score_log_goal')
        send_goals_excel(cid)
    elif way == texts['message_show']:
        score_goal_handler_text(message)
def score_reminder_handler(message):
    cid = message.chat.id
    way = message.text
    if way == texts['excel']:
        export_reminders_to_excel(cid,f'{cid}_score_log_reminder')
        send_reminders_excel(cid)
    elif way == texts['message_show']:
        score_reminder_handler_text(message)
def score_daily_handler(message):
    cid = message.chat.id
    way = message.text
    if way == texts['excel']:
        export_daily_to_excel(cid,f'{cid}_score_log_daily')
        send_daily_excel(cid)
    elif way == texts['message_show']:
        score_daily_handler_text(message)
def score_mix_handler(message):
    cid = message.chat.id
    way = message.text
    if way == texts['excel']:
        export_all_tasks_to_excel(cid,f'{cid}_score_log_all')
        send_all_tasks_excel(cid)
    elif way == texts['message_show']:
        score_all_handler_text(message)
#                      CREATE EXCEL PART                #

def calculate_score(status, score):
    if status in ("ACTIVE", "DELETED"):
        return 0
    return score if score is not None else 0

#           creating excels             #
def export_goals_to_excel(cid, file_name):
    data = show_tasks_goal(cid)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Goals"
    ws.append([texts['id'], texts['unvan'], texts['date'], texts['zaman'], texts['status'], texts['scores']])
    total_score = 0

    for goal_id, title, aim_date, created_time, status in data:
        scores = get_score_goal(cid, goal_id)
        score = calculate_score(status, scores[0][0] if scores else 0)
        total_score += score
        ws.append([cid, title, aim_date, created_time.time() if created_time else None, status, score])

    ws.append(["", "", "", "", texts['all_add'], total_score])
    wb.save(file_name)


def export_reminders_to_excel(cid, file_name):
    data = show_tasks_reminder(cid)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Reminders"
    ws.append([texts['id'], texts['unvan'], texts['date'], texts['zaman'], texts['status'], texts['scores']])
    total_score = 0

    for reminder_id, text, re_date, re_time, status in data:
        scores = get_score_reminder(cid, reminder_id)
        score = calculate_score(status, scores[0][0] if scores else 0)
        total_score += score
        ws.append([cid, text, re_date, re_time, status, score])

    ws.append(["", "", "", "", texts['all_add'], total_score])
    wb.save(file_name)


def export_daily_to_excel(cid, file_name):
    data = show_tasks_daily(cid)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Daily"
    ws.append([texts['id'], texts['unvan'], texts['date'], texts['zaman'], texts['status'], texts['scores']])
    total_score = 0

    for daily_id, text, plan_time, created_time, status in data:
        scores = get_score_daily(cid, daily_id)
        score = calculate_score(status, scores[0][0] if scores else 0)
        total_score += score
        date_val = created_time.date() if created_time else None
        ws.append([cid, text, date_val, plan_time, status, score])

    ws.append(["", "", "", "", texts['all_add'], total_score])
    wb.save(file_name)


def export_all_tasks_to_excel(cid, file_name):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "All Tasks"
    ws.append([texts['id'], texts['unvan'], texts['date'], texts['zaman'], texts['status'], texts['scores']])
    total_score = 0

    # Goals
    for goal_id, title, aim_date, created_time, status in show_tasks_goal(cid):
        scores = get_score_goal(cid, goal_id)
        score = calculate_score(status, scores[0][0] if scores else 0)
        total_score += score
        ws.append([cid, title, aim_date, created_time.time() if created_time else None, status, score])

    # Reminders
    for reminder_id, text, re_date, re_time, status in show_tasks_reminder(cid):
        scores = get_score_reminder(cid, reminder_id)
        score = calculate_score(status, scores[0][0] if scores else 0)
        total_score += score
        ws.append([cid, text, re_date, re_time, status, score])

    # Daily
    for daily_id, text, plan_time, created_time, status in show_tasks_daily(cid):
        scores = get_score_daily(cid, daily_id)
        score = calculate_score(status, scores[0][0] if scores else 0)
        total_score += score
        date_val = created_time.date() if created_time else None
        ws.append([cid, text, date_val, plan_time, status, score])

    ws.append(["", "", "", "", texts['all_add'], total_score])
    wb.save(file_name)


#         sending excels              #
def send_goals_excel(cid):
    file_name = f"goals_{cid}.xlsx"
    export_goals_to_excel(cid, file_name)
    with open(file_name, "rb") as f:
        bot.send_chat_action(cid, 'upload_document')
        bot.send_document(cid, f)
    os.remove(file_name)


def send_reminders_excel(cid):
    file_name = f"reminders_{cid}.xlsx"
    export_reminders_to_excel(cid, file_name)
    with open(file_name, "rb") as f:
        bot.send_chat_action(cid, 'upload_document')
        bot.send_document(cid, f)
    os.remove(file_name)


def send_daily_excel(cid):
    file_name = f"daily_{cid}.xlsx"
    export_daily_to_excel(cid, file_name)
    with open(file_name, "rb") as f:
        bot.send_chat_action(cid, 'upload_document')
        bot.send_document(cid, f)
    os.remove(file_name)


def send_all_tasks_excel(cid):
    file_name = f"all_tasks_{cid}.xlsx"
    export_all_tasks_to_excel(cid, file_name)
    with open(file_name, "rb") as f:
        bot.send_chat_action(cid, 'upload_document')
        bot.send_document(cid, f)
    os.remove(file_name)


#           sending text reports        #
def score_goal_handler_text(message):
    cid = message.chat.id
    tasks = show_tasks_goal(cid)
    text_lines = []
    total_score = 0

    for task_id, title, aim_date, created_time, status in tasks:
        score_data = get_score_goal(cid, task_id)
        score = calculate_score(status, score_data[0][0] if score_data else 0)
        total_score += score
        text_lines.append(
            f"[GOAL]\n"
            f"{texts['unvan']} : {title}\n"
            f"{texts['date']} : {aim_date}\n"
            f"{texts['created']} :  {created_time}\n"
            f"{texts['status']} : {status}\n"
            f"{texts['scores']} : {score}\n"
            f"-----------------------"
        )

    text_lines.append(f"{texts['all_add']} {total_score}")
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, "\n".join(text_lines))


def score_reminder_handler_text(message):
    cid = message.chat.id
    tasks = show_tasks_reminder(cid)
    text_lines = []
    total_score = 0

    for task_id, title, remi_date, remi_time, status in tasks:
        score_data = get_score_reminder(cid, task_id)
        score = calculate_score(status, score_data[0][0] if score_data else 0)
        total_score += score
        text_lines.append(
            f"[REMINDER]\n"
            f"{texts['unvan']}: {title}\n"
            f"{texts['date']}: {remi_date}\n"
            f"{texts['zaman']}: {remi_time}\n"
            f"{texts['status']}: {status}\n"
            f"{texts['scores']}: {score}\n"
            f"-----------------------"
        )

    text_lines.append(f"{texts['all_add']} : {total_score}")
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, "\n".join(text_lines))


def score_daily_handler_text(message):
    cid = message.chat.id
    tasks = show_tasks_daily(cid)
    text_lines = []
    total_score = 0

    for task_id, title, plan_time, created_time, status in tasks:
        score_data = get_score_daily(cid, task_id)
        score = calculate_score(status, score_data[0][0] if score_data else 0)
        total_score += score
        text_lines.append(
            f"[DAILY]\n"
            f"{texts['unvan']}: {title}\n"
            f"{texts['zaman']} : {plan_time}\n"
            f"{texts['created']} : {created_time}\n"
            f"{texts['status']}: {status}\n"
            f"{texts['scores']}: {score}\n"
            f"-----------------------"
        )

    text_lines.append(f"{texts['all_add']} : {total_score}")
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, "\n".join(text_lines))


def score_all_handler_text(message):
    cid = message.chat.id
    text_lines = []
    total_score = 0

    # Goals
    for task_id, title, aim_date, created_time, status in show_tasks_goal(cid):
        score_data = get_score_goal(cid, task_id)
        score = calculate_score(status, score_data[0][0] if score_data else 0)
        total_score += score
        text_lines.append(
            f"[GOAL]\n{texts['unvan']}: {title}\n{texts['date']}: {aim_date}\n{texts['created']}: {created_time}\n"
            f"{texts['status']}: {status}\n{texts['scores']}: {score}\n-----------------------"
        )

    # Reminders
    for task_id, title, remi_date, remi_time, status in show_tasks_reminder(cid):
        score_data = get_score_reminder(cid, task_id)
        score = calculate_score(status, score_data[0][0] if score_data else 0)
        total_score += score
        text_lines.append(
            f"[REMINDER]\n{texts['unvan']}: {title}\n{texts['date']}: {remi_date}\n{texts['zaman']}: {remi_time}\n"
            f"{texts['status']}: {status}\n{texts['scores']}: {score}\n-----------------------"
        )

    # Daily
    for task_id, title, plan_time, created_time, status in show_tasks_daily(cid):
        score_data = get_score_daily(cid, task_id)
        score = calculate_score(status, score_data[0][0] if score_data else 0)
        total_score += score
        text_lines.append(
            f"[DAILY]\n{texts['unvan']}: {title}\n {texts['zaman']}: {plan_time}\n{texts['created']} : {created_time}\n"
            f"{texts['status']}: {status}\n{texts['scores']}: {score}\n-----------------------"
        )

    text_lines.append(f"💰 {texts['all_add']}: {total_score}")
    bot.send_chat_action(cid, 'typing')
    bot.send_message(cid, "\n".join(text_lines))


########################                         CALLBACK                           HANDLERS                               ########################
@bot.callback_query_handler(func=lambda call: True)
def call_handler(call):
    call_id = call.id
    cid = call.message.chat.id
    mid = call.message.message_id
    firstname = call.from_user.first_name
    data = call.data
    original_markup = call.message.reply_markup
    bot.answer_callback_query(call_id, data)
    bot.edit_message_reply_markup(chat_id=cid, message_id=mid, reply_markup=None)
    bot.answer_callback_query(call_id, texts['wait'])
    time.sleep(0.1)
    bot.edit_message_reply_markup(chat_id=cid, message_id=mid, reply_markup=original_markup)
    try:
        if data == texts['goal1']:
            inline = InlineKeyboardMarkup()
            inline.add(InlineKeyboardButton(texts['goal_add'],callback_data=texts['goal_add1']),InlineKeyboardButton(texts['goal_remove'],callback_data=texts['goal_remove1']))
            inline.add(InlineKeyboardButton(texts['goal_edit'],callback_data=texts['goal_edit1']),InlineKeyboardButton(texts['goal_show'],callback_data=texts['goal_show1']))
            inline.add(InlineKeyboardButton(texts['goal_report'],callback_data=texts['goal_scores']),InlineKeyboardButton(texts['removed_goals'],callback_data=texts['removed_goals1']))
            inline.add(InlineKeyboardButton(texts['done_goals'],callback_data=texts['goals1_done']),InlineKeyboardButton(texts['undone_goals'],callback_data=texts['undone_goals1']))
            inline.add(InlineKeyboardButton(texts['btn_back'],callback_data=texts['back1']))
            text = (texts['goal'])
            bot.edit_message_text(chat_id=cid, message_id=mid, text=text, reply_markup=inline)
        elif data == texts['reminder1']:
            inline = InlineKeyboardMarkup()
            inline.add(InlineKeyboardButton(texts['reminder_add'],callback_data=texts['reminder_add1']),InlineKeyboardButton(texts['reminder_remove'],callback_data=texts['reminder_remove1']))
            inline.add(InlineKeyboardButton(texts['reminder_edit'],callback_data=texts['reminder_edit1']),InlineKeyboardButton(texts['reminder_show'],callback_data=texts['reminder_show1']))
            inline.add(InlineKeyboardButton(texts['reminder_report'],callback_data=texts['reminder_scores']),InlineKeyboardButton(texts['removed_rems'],callback_data=texts['removed_rems1']))
            inline.add(InlineKeyboardButton(texts['done_rems'],callback_data=texts['rems1_done']),InlineKeyboardButton(texts['undone_rems'],callback_data=texts['undone_rems1']))
            inline.add(InlineKeyboardButton(texts['btn_back'],callback_data=texts['back1']))
            text = (texts['reminder'])
            bot.edit_message_text(chat_id = cid,message_id = mid , text = text ,reply_markup=inline)

        elif data == texts['daily1']:
            inline = InlineKeyboardMarkup()
            inline.add(InlineKeyboardButton(texts['daily_add'],callback_data=texts['daily_add1']),InlineKeyboardButton(texts['daily_remove'],callback_data=texts['daily_remove1']))
            inline.add(InlineKeyboardButton(texts['daily_edit'],callback_data=texts['daily_edit1']),InlineKeyboardButton(texts['daily_show'],callback_data=texts['daily_show1']))
            inline.add(InlineKeyboardButton(texts['daily_report'],callback_data=texts['daily_scores']),InlineKeyboardButton(texts['removed_daily'],callback_data=texts['removed_daily1']))
            inline.add(InlineKeyboardButton(texts['done_daily'],callback_data=texts['daily1_done']),InlineKeyboardButton(texts['undone_daily'],callback_data=texts['undone_daily1']))
            inline.add(InlineKeyboardButton(texts['btn_back'],callback_data=texts['back1']))
            text = (texts['daily_plan'])
            bot.edit_message_text(chat_id=cid,message_id = mid  ,text = text ,reply_markup=inline)

        elif data == texts['motive1']:
            inline = InlineKeyboardMarkup()
            inline.add(InlineKeyboardButton(texts['motive_activate'],callback_data=texts['motive_activate1']),InlineKeyboardButton(texts['motive_deactivate'],callback_data=texts['motive_deactivate1']))
            inline.add(InlineKeyboardButton(texts['motive_edit'],callback_data=texts['edit_send_time1']),InlineKeyboardButton(texts['btn_back'],callback_data=texts['back1']))
            send_time = time_motive(cid)
            if send_time:
                time_text = str(send_time)
            else:
                time_text = texts['nothing']
            text = f"{texts['motive']}\n{texts['your_time']}\n{time_text}"
            bot.edit_message_text(chat_id=cid,message_id = mid , text = text,reply_markup=inline)

        elif data == texts['score1']:
            inline = InlineKeyboardMarkup()
            inline = InlineKeyboardMarkup()
            inline.add(InlineKeyboardButton(texts['score_goal'],callback_data=texts['goal_scores']),InlineKeyboardButton(texts['score_reminder'],callback_data=texts['reminder_scores']))
            inline.add(InlineKeyboardButton(texts['all_score'],callback_data=texts['all_scores'])),
            inline.add(InlineKeyboardButton(texts['score_daily'],callback_data = texts['daily_scores']),InlineKeyboardButton(texts['btn_back'],callback_data=texts['back1']))
            text = (texts['score'])
            bot.edit_message_text(chat_id=cid,message_id = mid,text = text,reply_markup=inline)

        elif data == texts["account1"]:
            inline = InlineKeyboardMarkup()
            inline.add(InlineKeyboardButton(texts['account_add'],callback_data=texts['add_info1']),InlineKeyboardButton(texts['account_show'],callback_data=texts['show_info1']))
            inline.add(InlineKeyboardButton(texts['account_edit'],callback_data=texts['edit_info1']),InlineKeyboardButton(texts['account_remove'],callback_data=texts['remove_info1']))
            inline.add(InlineKeyboardButton(texts['btn_back'],callback_data=texts['back1']))
            text = (texts['account'])
            bot.edit_message_text(chat_id=cid,message_id=mid,text = text ,reply_markup=inline)

        elif data == texts['back1']:
            inline = InlineKeyboardMarkup()
            inline.add(InlineKeyboardButton(texts['btn_goal'], callback_data=texts['goal1']), InlineKeyboardButton(texts['btn_reminder'], callback_data=texts['reminder1']))
            inline.add(InlineKeyboardButton(texts['btn_daily'], callback_data=texts['daily1']), InlineKeyboardButton(texts['btn_motive'], callback_data=texts['motive1']))
            inline.add(InlineKeyboardButton(texts['btn_score'], callback_data=texts['score1']), InlineKeyboardButton(texts['btn_account'], callback_data=texts['account1']))
            inline.add(InlineKeyboardButton(texts['talkai'],callback_data=texts['ai_call']))
            inline.add(InlineKeyboardButton(texts['contact_us'], url="https://t.me/mrpocker"),InlineKeyboardButton(texts['share_us'], callback_data=texts['share_link']))
            text = texts['start']
            bot.edit_message_text(chat_id=cid, message_id=mid, text=text, reply_markup=inline)
    #                         GOAL ADD HANDLERS                         #
        elif data == texts['goal_add1']:
            cid = call.message.chat.id

            User_data[cid] = {}
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['goal_ask_title'])
            bot.register_next_step_handler(call.message, add_goal_register)
    #                         GOAL REMOVE HANDLERS                         #
        elif data == texts['goal_remove1']:
            cid = call.message.chat.id
            mid = call.message.message_id
            add_reaction(cid, mid, "👀")       
            time.sleep(0.5)
            User_data[cid] = {}

            if show_goal(call.message):
                bot.send_chat_action(cid, 'typing')
                bot.send_message(cid, texts['goal_ask_remove'])
                bot.register_next_step_handler(call.message, goal_remove_loop)
            else:
                Goal1_message_handler(cid)
    #                         GOAL SHOW HANDLERS                         #
        elif data == texts['goal_show1']:
            show_goal(call.message)
    #                         GOAL EDIT HANDLERS                         #
        elif data == texts['goal_edit1']:
            cid = call.message.chat.id
            mid = call.message.message_id
            add_reaction(cid,mid,"👀")        
            time.sleep(0.5)
            User_data[cid] = {}
            show_goal(call.message)
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['goal_ask_edit'])
            bot.register_next_step_handler(call.message,edit_goal)
    #                         SHOW REMOVED GOAL HANDLERS                         #
        elif data == texts['removed_goals1']:
            cid = call.message.chat.id
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['deleteds'])
            bot.send_message(cid,show_deleted_goal(cid))
    #                         SHOW DONE GOALS HANDLERS                         #
        elif data == texts['goals1_done']:
            cid = call.message.chat.id
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['dons'])
            bot.send_message(cid,show_done_goals(cid))
    #                         SHOW UNDONE GOALS HANDLERS                         #
        elif data == texts['undone_goals1']:
            cid = call.message.chat.id
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['undons'])
            bot.send_message(cid,show_undone_goals(cid))
    #                         REMINDER ADD HANDLERS                         #
        elif data == texts['reminder_add1']:
            cid = call.message.chat.id
            mid = call.message.message_id
            add_reaction(cid,mid,"👀")       
            time.sleep(0.5)
            User_data[cid] = {}
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['reminder_ask_title'])
            bot.register_next_step_handler(call.message,handler_reminder1)
    #                         REMINDER REMOVE HANDLERS                         #
        elif data == texts['reminder_remove1']:
            cid = call.message.chat.id
            mid = call.message.message_id
            add_reaction(cid,mid,"👀")        
            time.sleep(0.5)
            User_data[cid] = {}
            show_reminder(call.message)
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['reminder_ask_remove'])
            bot.register_next_step_handler(call.message,remove_reminder1)
    #                         REMINDER EDIT HANDLERS                         #
        elif data == texts['reminder_edit1']:
            cid = call.message.chat.id
            mid = call.message.message_id
            add_reaction(cid,mid,"👀")       
            time.sleep(0.5)
            User_data[cid] = {}
            show_reminder(call.message)
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['reminder_select'])
            bot.register_next_step_handler(call.message,edit_reminder1)
    #                         REMINDER SHOW HANDLERS                         #
        elif data == texts['reminder_show1']:
            show_reminder(call.message)
    #                         DELETED REMINDERS HANDLERS                         #
        elif data == texts['removed_rems1']:
            cid = call.message.chat.id
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['deleteds'])
            bot.send_message(cid,show_deleted_reminders(cid))
    #                         SHOW DONE REMINDERS HANDLERS                         #
        elif data == texts['rems1_done']:
            cid = call.message.chat.id
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['dons'])
            bot.send_message(cid,show_done_reminders(cid))
    #                         SHOW UNDONE REMINDERS HANDLERS                         #
        elif data == texts['undone_rems1']:
            cid = call.message.chat.id
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['undons'])
            bot.send_message(cid,show_undone_reminder(cid))
    #                         DAILYPLAN ADD HANDLERS                         #
        elif data == texts['daily_add1']:
            cid = call.message.chat.id
            mid = call.message.message_id
            add_reaction(cid,mid,"👀")       
            User_data[cid] = {'daily_tasks': [], 'current_task': None}  
            time.sleep(0.5)
            keyboard1 = ReplyKeyboardMarkup(resize_keyboard=True)
            keyboard1.add(texts['btn_stop'])
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid, texts['daily_ask_task'], reply_markup=keyboard1)
            bot.register_next_step_handler(call.message, save_daily)
    #                         DAILYPLAN EDIT HANDLERS                         #
        elif data == texts['daily_edit1']:
            cid = call.message.chat.id
            mid = call.message.message_id
            add_reaction(cid,mid,"👀")        
            time.sleep(0.5)
            User_data[cid] = {}
            if show_daily_plan(call.message) == True:
                bot.send_chat_action(cid, 'typing')
                bot.send_message(cid,texts['edit_select_id'])
                bot.register_next_step_handler(call.message,edit_title_daily)
    #                         DAILYPLAN REMOVE HANDLERS                         #
        elif data == texts['daily_remove1']:
            cid = call.message.chat.id
            mid = call.message.message_id
            add_reaction(cid,mid,"👀")
            time.sleep(0.5)
            User_data[cid] = {}
            show_daily_plan(call.message)
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['goal_ask_remove'])
            bot.register_next_step_handler(call.message,remove_daily)
    #                         DAILYPLAN SHOW HANDLERS                         #     
        elif data == texts['daily_show1']:
            show_daily_plan(call.message)
        elif data == texts['removed_daily1']:
    #                         DELETED DAILY PLANS HANDLERS                         #
            cid = call.message.chat.id
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['deleteds'])
            bot.send_message(cid,show_deleted_daily(cid))
    #                         SHOW DONE REMINDERS HANDLERS                         #
        elif data == texts['daily1_done']:
            cid = call.message.chat.id
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['dons'])
            bot.send_message(cid,show_done_daily(cid))
    #                         SHOW UNDONE REMINDERS HANDLERS                         #
        elif data == texts['undone_daily1']:
            cid = call.message.chat.id
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['undons'])
            bot.send_message(cid,show_undone_daily(cid))
    #                        MOTIVE ACTIVATE HANDLERS                         # 
        elif data == texts['motive_activate1']:
            cid = call.message.chat.id
            mid = call.message.message_id
            add_reaction(cid, mid, "👀")
            time.sleep(0.5)
            cids = get_cid_motive()
            if cid in cids:
                bot.send_chat_action(cid, 'typing')
                bot.send_message(cid, texts['already_motive'])
                return
            else:
                User_data[cid] = {} 
                bot.send_chat_action(cid, 'typing')
                bot.send_message(cid, texts['motive_edit_time'])  
                bot.register_next_step_handler(call.message, save_motive_time)  

    #                        MOTIVE DEACTIVATE HANDLERS                         #
        elif data == texts['motive_deactivate1']:
            cid = call.message.chat.id
            mid = call.message.message_id
            add_reaction(cid,mid,"👀")
            time.sleep(0.5)
            cids1 = get_cid_motive()
            if cid not in cids1:
                bot.send_chat_action(cid, 'typing')
                bot.send_message(cid,texts['already_deactive'])
            else:
                delete_motive(cid)
                bot.send_chat_action(cid, 'typing')
                bot.send_message(cid,texts['motive_deactivate_msg'])
    #                        MOTIVE EDIT HANDLERS                         #
        elif data == texts['edit_send_time1']:
            cid = call.message.chat.id
            mid = call.message.message_id
            add_reaction(cid,mid,"👀")
            time.sleep(0.5)
            User_data[cid] = {}
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['motive_edit_time'])
            bot.register_next_step_handler(call.message,edit_motive)
    #                        USER ADD DATA HANDLERS                       #
        elif data == texts['add_info1']:
            cid = call.message.chat.id
            mid = call.message.message_id
            add_reaction(cid,mid,"👀")
            time.sleep(0.5)
            show_user_data1(call.message)
            User_data[cid] = {}
            keyboard2 = ReplyKeyboardMarkup(resize_keyboard=True)
            keyboard2.add(texts['yes'],texts['no'])
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['add'],reply_markup=keyboard2)
            bot.register_next_step_handler(call.message,edit_user_data)
        elif data == texts['city']:
            cid = call.message.chat.id
            mid = call.message.chat.id
            if check_city(cid) == False:
                User_data[cid] = {}
                bot.send_chat_action(cid, 'typing')
                bot.send_message(cid,texts['ask_city'],reply_markup=ReplyKeyboardRemove())
                bot.register_next_step_handler(call.message,set_city)
            else:
                bot.send_chat_action(cid, 'typing')
                bot.send_message(cid,texts['already'],reply_markup=ReplyKeyboardRemove())
        elif data == texts['number']:
            cid = call.message.chat.id
            User_data[cid] = {}
            if check_number(cid) == False:
                keyboard3 = ReplyKeyboardMarkup(resize_keyboard=True)
                button_yes = KeyboardButton(texts['yes'], request_contact=True)
                button_no = KeyboardButton(texts['no'])
                keyboard3.add(button_yes, button_no)
                bot.send_chat_action(cid, 'typing')
                bot.send_message(cid, texts['contact'], reply_markup=keyboard3)
                bot.register_next_step_handler(call.message,set_number)
            else:
                bot.send_chat_action(cid, 'typing')
                bot.send_message(cid,texts['already'],reply_markup=ReplyKeyboardRemove())
        elif data == texts['gender']:
            cid = call.message.chat.id
            if check_gender(cid) == False:
                User_data[cid] = {}
                keyboard4 = ReplyKeyboardMarkup(resize_keyboard=True)
                keyboard4.add(texts['man'],texts['woman'])
                bot.send_chat_action(cid, 'typing')
                bot.send_message(cid,texts['ask_gender'],reply_markup=keyboard4)
                bot.register_next_step_handler(call.message,set_gender)
            else:
                bot.send_chat_action(cid, 'typing')
                bot.send_message(cid,texts['already'],reply_markup=ReplyKeyboardRemove())
    #                        USER EDIT DATA HANDLERS                       #
        elif data == texts['edit_info1']:
            cid = call.message.chat.id
            mid = call.message.message_id
            add_reaction(cid,mid,"👀")
            time.sleep(0.5)
            show_user_data1(call.message)
            User_data[cid] = {}
            keyboard2 = ReplyKeyboardMarkup(resize_keyboard=True)
            keyboard2.add(texts['yes'],texts['no'])
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['edit'],reply_markup=keyboard2)
            bot.register_next_step_handler(call.message,edit_user_data1)
        elif data == texts['city_edit']:
            cid = call.message.chat.id
            User_data[cid] = {}
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['ask_city'])
            bot.register_next_step_handler(call.message,edit_city)
        elif data == texts['name_edit']:
            cid = call.message.chat.id
            User_data[cid] = {}
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['new_name'])
            bot.register_next_step_handler(call.message,edit_name)
        elif data == texts['gender_edit']:
            cid = call.message.chat.id
            User_data[cid] = {}
            keyboard5 = ReplyKeyboardMarkup(resize_keyboard=True)
            keyboard5.add(texts['man'],texts['woman'])
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['ask_gender'],reply_markup=keyboard5)
            bot.register_next_step_handler(call.message,edit_gender)
        elif data == texts['username_edit']:
            cid = call.message.chat.id
            username = call.message.chat.username
            update_user_data(cid,None,username,None,None,None,None,None)
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['edited'])
        elif data == texts['edit_age']:
            cid = call.message.chat.id
            User_data[cid] = {}
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['ask_new_age'])
            bot.register_next_step_handler(call.message,edit_age)
        elif data == texts['edit_number']:
            cid = call.message.chat.id
            User_data[cid] = {}
            if check_number(cid) == False:
                keyboard3 = ReplyKeyboardMarkup(resize_keyboard=True)
                button_yes = KeyboardButton(texts['yes'], request_contact=True)
                button_no = KeyboardButton(texts['no'])
                keyboard3.add(button_yes, button_no)
                bot.send_chat_action(cid, 'typing')
                bot.send_message(cid, texts['contact'], reply_markup=keyboard3)
                bot.register_next_step_handler(call.message,edit_number)
            else:
                bot.send_chat_action(cid, 'typing')
                bot.send_message(cid,texts['already'],reply_markup=ReplyKeyboardRemove())
    #                       SHOW USER DATA                            #
        elif data == texts['show_info1']:
            cid = call.message.chat.id
            show_user_data1(call.message)
    #                       REMOVE USER DATA                          #
        elif data == texts['remove_info1']:
            cid = call.message.chat.id
            mid = call.message.message_id
            add_reaction(cid,mid,"👀")
            time.sleep(0.5)
            show_user_data1(call.message)
            User_data[cid] = {}
            keyboard2 = ReplyKeyboardMarkup(resize_keyboard=True)
            keyboard2.add(texts['yes'],texts['no'])
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['remove'],reply_markup=keyboard2)
            bot.register_next_step_handler(call.message,remove_user_data)
        elif data == texts['gender_remove']:
            cid = call.message.chat.id
            set_field_null_user(cid,"GENDER")
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['removed'])
        elif data == texts['city_remove']:
            cid = call.message.chat.id
            set_field_null_user(cid,"CITY")
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['removed'])
        elif data == texts['number_remove']:
            cid = call.message.chat.id
            set_field_null_user(cid,"NUMBER")
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['removed'])
        elif data == texts['username_remove']:
            cid = call.message.chat.id
            set_field_null_user(cid,"USERNAME")
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['removed'])
        elif data == texts['name_remove']:
            cid = call.message.chat.id
            set_field_null_user(cid,"FULLNAME")
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['removed'])
        elif data == texts['age_remove']:
            cid = call.message.chat.id
            set_field_null_user(cid,"AGE")
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['removed'])
    #                  SCORE HANDLER                        #
        elif data == texts['goal_scores']:
            cid = call.message.chat.id
            mid = call.message.message_id
            keyboard7 = ReplyKeyboardMarkup(resize_keyboard=True)
            keyboard7.add(texts['excel'],texts['message_show'])
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['way'],reply_markup=keyboard7)
            bot.register_next_step_handler(call.message,score_goal_handler)
        elif data == texts['reminder_scores'] :
            cid = call.message.chat.id
            mid = call.message.message_id
            keyboard7 = ReplyKeyboardMarkup(resize_keyboard=True)
            keyboard7.add(texts['excel'],texts['message_show'])
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['way'],reply_markup=keyboard7)
            bot.register_next_step_handler(call.message,score_reminder_handler)
        elif data == texts['daily_scores']:
            cid = call.message.chat.id
            mid = call.message.message_id
            keyboard7 = ReplyKeyboardMarkup(resize_keyboard=True)
            keyboard7.add(texts['excel'],texts['message_show'])
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['way'],reply_markup=keyboard7)
            bot.register_next_step_handler(call.message,score_daily_handler)
        elif data == texts['all_scores']:
            cid = call.message.chat.id
            mid = call.message.message_id
            keyboard7 = ReplyKeyboardMarkup(resize_keyboard=True)
            keyboard7.add(texts['excel'],texts['message_show'])
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid,texts['way'],reply_markup=keyboard7)
            bot.register_next_step_handler(call.message,score_mix_handler)
    #               CHAT  TO AI                             #
        elif call.data == texts["ai_call"]:
            cid = call.message.chat.id
            stop_button = InlineKeyboardMarkup()
            stop_button.add(InlineKeyboardButton(texts['stop_chat'], callback_data=texts['stop_call']))
            active_chats[cid] = True
            bot.send_chat_action(cid, 'typing')
            send_inline_auto(cid, texts['chat_started'], reply_markup=stop_button)
        elif call.data == texts["stop_chat"]: 
            active_chats[cid] = False
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid, texts['chat_stopped'])
            Back_message_handler(call.message)
    #                   REMIND REMIND MAIN PART                    #
        elif data.startswith('STOP'):
            rid = int(data.split("_")[2])
            reminder_type = data.split("_")[1]
            bot.edit_message_reply_markup(chat_id=cid, message_id=mid, reply_markup=None)
            keyboard6 = ReplyKeyboardMarkup(resize_keyboard=True)
            keyboard6.add(texts['yes'], texts['no'])
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid, texts['really'], reply_markup=keyboard6)

            if reminder_type == 'REMINDER':
                bot.register_next_step_handler(call.message, lambda m: stop_reminder(m, rid))
            elif reminder_type == 'DAILY':
                bot.register_next_step_handler(call.message, lambda m: stop_daily(m, rid))
            elif reminder_type == 'GOAL':
                bot.register_next_step_handler(call.message, lambda m: stop_goal(m, rid))

        elif data.startswith('SNOOZE'):
            rid = int(data.split("_")[-1])
            reminder_type = data.split("_")[1]
            bot.edit_message_reply_markup(chat_id=cid, message_id=mid, reply_markup=None)

            try:
                if reminder_type == 'REMINDER':
                    snooze_reminder(rid, minutes=15)
                elif reminder_type == 'DAILY':
                    snooze_reminder(rid, minutes=15)
                elif reminder_type == 'GOAL':
                    snooze_reminder(rid, minutes=15)
                bot.send_chat_action(cid, 'typing')
                bot.send_message(cid, texts['snoozing'])
            except Exception as e:
                bot.send_chat_action(cid, 'typing')
                bot.send_message(cid, f"{texts['error_snoozing']} : {e}")

        elif data.startswith('DONE'):
            rid = int(data.split("_")[2])
            reminder_type = data.split("_")[1]
            bot.edit_message_reply_markup(chat_id=cid, message_id=mid, reply_markup=None)

            inline1 = InlineKeyboardMarkup()
            inline1.add(InlineKeyboardButton("1", callback_data=f"score_1_{rid}_{reminder_type}"),InlineKeyboardButton("2", callback_data=f"score_2_{rid}_{reminder_type}"),InlineKeyboardButton("3", callback_data=f"score_3_{rid}_{reminder_type}"))
            inline1.add(InlineKeyboardButton("4", callback_data=f"score_4_{rid}_{reminder_type}"),InlineKeyboardButton("5", callback_data=f"score_5_{rid}_{reminder_type}"),InlineKeyboardButton("6", callback_data=f"score_6_{rid}_{reminder_type}"))
            inline1.add(InlineKeyboardButton("7", callback_data=f"score_7_{rid}_{reminder_type}"),InlineKeyboardButton("8", callback_data=f"score_8_{rid}_{reminder_type}"),InlineKeyboardButton("9", callback_data=f"score_9_{rid}_{reminder_type}"))
            inline1.add(InlineKeyboardButton("10", callback_data=f"score_10_{rid}_{reminder_type}"))
            bot.send_chat_action(cid, 'typing')
            send_inline_auto(cid, texts['happy'], reply_markup=inline1)

        elif data.startswith("score"):

            parts = data.split("_")
            user_score = int(parts[1])
            rid = int(parts[2])
            score_type = parts[3]

            score_map = {1: -4,2: -3,3: -2,4: -1,5: 0,6: 1,7: 2,8: 3,9: 4,10: 5}
            score = score_map.get(user_score)

            if score_type == 'REMINDER':
                update_data_Reminder(rid,None,"DONE",None,None,None,None,None,None)
                insert_score_log(cid, None, rid, None, 0, score, 0, False, True, False,'DONE')
            elif score_type == 'DAILY':
                daily_id = get_daily_id(rid)
                update_data_Reminder(rid,None,"ACTIVE",None,None,None,None,None,None)
                update_data_DailyPlan(daily_id,None,None,"ACTIVE")
                insert_score_log(cid, None, None, rid, 0, 0, score, False, False, True,'DONE')
            elif score_type == 'GOAL':
                goal_id = get_goal_id(rid)
                update_data_Reminder(rid,None,"DONE",None,None,None,None,None,None)
                update_data_Goal(goal_id,None,None,"DONE",None)
                insert_score_log(cid, rid, None, None, score, 0, 0, True, False, False),'DONE'

            update_score_todate(cid)

            if user_score == 0:
                text = texts['disappoint']
            elif user_score < 5:
                text = texts['bad']
            elif user_score == 5:
                text = texts['soso']
            elif user_score < 10:
                text = texts['good']
            else:
                text = texts['great']

            bot.edit_message_text(chat_id=cid, message_id=mid, text=text, reply_markup=None)

        elif data == texts['share_link']:
            cid = call.message.chat.id 
            user_share_link = f"https://t.me/yourlifematebot?start={cid}"
            bot.send_chat_action(cid, 'typing')
            bot.send_message(cid, f"{texts['your_link']}\n{user_share_link}\n{texts['add_share']}")
    except Exception as e:
        bot.send_message(cid, texts['error_inline'])


#                     MAIN REMINDER COMMANDS                    #
def check_reminders():
    iran_tz = pytz.timezone("Asia/Tehran")
    sent_ids = {}
    sent_ids.clear()
    
    while True:
        try:
            now_iran = datetime.now(iran_tz) 
            current_date_greg = now_iran.strftime("%Y-%m-%d")
            current_time_hhmm = now_iran.strftime("%H:%M")
            current_time_hhmmss = now_iran.strftime("%H:%M:%S")
            print(f"[reminder] tick @ {current_date_greg} {current_time_hhmmss} (IR)")
            
            reminds = get_remind(current_date_greg, current_time_hhmm)
            print(f"[reminder] fetched {len(reminds)} items")

            for r in reminds:
                try:
                    rid = r.get("ID")
                    if sent_ids.get(rid) == current_time_hhmm:
                        continue 
                    print(f"[reminder] processing ID={rid} -> {r}")
                    if r.get("IS_DAILY"):
                        reminder_type = 'DAILY'
                        reminder_title = texts["daily_remind"]
                    elif r.get("IS_GOAL"):
                        reminder_type = "GOAL"
                        reminder_title = texts["goal_remind"]
                    else:
                        reminder_type = 'REMINDER'
                        reminder_title = texts["remind"]

                    shamsi_date = _to_jalali_str(r.get("REMI_DATE"))
                    remi_time = r.get("REMI_TIME")
                    if isinstance(remi_time, timedelta):
                        hours, remainder = divmod(remi_time.seconds, 3600)
                        minutes = remainder // 60
                        remi_time_str = f"{hours:02d}:{minutes:02d}"
                    else:
                        remi_time_str = str(remi_time)

                    msg = (
                        f"⏰ {reminder_title}\n\n"
                        f"📌 {r.get('REMI_TEXT','')}\n"
                        f"🕒 {remi_time_str}\n"
                        f"📅 {shamsi_date}"
                    )
                    kb = InlineKeyboardMarkup()
                    kb.add(
                        InlineKeyboardButton(
                            texts['stop_remind'], 
                            callback_data=f"{'STOP'}_{reminder_type}_{rid}"
                        ),
                        InlineKeyboardButton(
                            texts['snooze_remind'], 
                            callback_data=f"{'SNOOZE'}_{reminder_type}_{rid}"
                        ),
                        InlineKeyboardButton(
                            texts['done_remind'], 
                            callback_data=f"{'DONE'}_{reminder_type}_{rid}"
                        )
                    )
                    send_inline_auto(r["USER_ID"], msg, reply_markup=kb)
                    print(f"[reminder] sent to user={r['USER_ID']} (ID={rid})")
                    sent_ids[rid] = current_time_hhmm

                    if r.get("IS_DAILY"):
                        daily_remind(rid)
                        print(f"[reminder] daily advanced (ID={rid})")

                except Exception as item_err:
                    print(f"[reminder][ITEM ERROR] ID={r.get('ID')} -> {item_err}")

        except Exception as loop_err:
            print(f"[reminder][LOOP ERROR] {loop_err}")

        time.sleep(10)

reminder_thread = threading.Thread(target=check_reminders, daemon=True)
reminder_thread.start()

#                     MAIN GOAL COMMANDS                    #
def check_goals():
    iran_tz = pytz.timezone("Asia/Tehran")

    while True:
        try:
            now_iran = datetime.now(iran_tz)
            current_date = now_iran.date()
            current_time = now_iran.strftime("%H:%M:%S")
            print(f"[goal_followup] tick @ {current_date} {current_time}")

            goals = get_active_goals()  

            for g in goals:
                try:
                    goal_id = g["ID"]
                    user_id = g["USER_ID"]
                    title = g["GOAL_TITLE"]
                    created_time = g["CREATED_TIME"].date()
                    aim_date = g["AIM_DATE"]
                    status = g["STATUS"]
                    last_followup = g.get("LAST_UPDATE")

                    if status != "ACTIVE":
                        continue

                    if current_date > aim_date:
                        continue

                    days_passed = (current_date - created_time).days

                    if days_passed > 0 and days_passed % 3 == 0:
                    
                        if last_followup and last_followup.date() == current_date:
                            continue

                        msg = (
                            f"{texts['last_goal']} : {title}\n\n"
                            f"{texts['flw']} {days_passed} {texts['passed']}\n"
                            f"{texts['do_it']}"
                        )
            
                        bot.send_message(user_id, msg)

                        #last_send
                        update_goal_followup(goal_id)

                        print(f"[goal_followup] sent follow-up for goal={goal_id}, user={user_id}")

                except Exception as item_err:
                    print(f"[goal_followup][ITEM ERROR] goal={g.get('ID')} -> {item_err}")

        except Exception as loop_err:
            print(f"[goal_followup][LOOP ERROR] {loop_err}")

        time.sleep(600) 

goal_thread = threading.Thread(target=check_goals, daemon=True)
goal_thread.start()

def check_motive():
    sent_motives = {}
    sent_motives.clear()
    while True:
        iran_tz = pytz.timezone("Asia/Tehran")
        now_iran = datetime.now(iran_tz) 
        current_time_hhmmss = now_iran.strftime("%H:%M")
        user_ids = get_motive(current_time_hhmmss)
        if user_ids:
            url = "https://zenquotes.io/api/random"
            res = requests.get(url)
            data = res.json()
            text = f"{data[0]['q']} -- {data[0]['a']}"
            translated_text = GoogleTranslator(source='en', target='fa').translate(text)

            for cid in user_ids:
                if (cid,current_time_hhmmss) not in sent_motives:
                    bot.send_chat_action(cid, 'typing')
                    bot.send_message(cid, translated_text)
                    sent_motives[(cid, current_time_hhmmss)] = True
        time.sleep(10)


motive_send = threading.Thread(target=check_motive, daemon=True)
motive_send.start()
    ########################                                                      REQUESTS                                          ########################
def ask_openai(prompt):
    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {open_ai_key}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "gpt-4o-mini",
        "messages": [{"role": "user", "content": prompt}]
    }
    r = requests.post(url, headers=headers, json=data)
    if r.status_code == 200:
        resp = r.json()
        return resp["choices"][0]["message"]["content"]
    else:
        return f"error from open ai: {r.text}"

def add_reaction(chat_id, message_id, emoji):
    url = f"https://api.telegram.org/bot{token}/setMessageReaction"
    payload = {
        "chat_id": chat_id,
        "message_id": message_id,
        "reaction": [
            {
                "type": "emoji",
                "emoji": emoji
            }
        ],
        "is_big": True  
    }

    response = requests.post(url, json=payload)
    if response.status_code == 200:
        print("reacted")
    else:
        print("error in reacting", response.text)

show_seconds = 2      
max_send_msg = 2       
bantime = 120          
def is_banned(cid):
    if cid in ban_time:
        if time.time() < ban_time[cid]:
            return True
        else:
            ban_time.pop(cid)
    return False

def ask_openai(prompt):
    return f"جواب OpenAI به: {prompt}"

def send_inline_auto(cid, reply, reply_markup=None):
    bot.send_message(cid, reply, reply_markup=reply_markup)

@bot.message_handler(func=lambda message: True,content_types=['text', 'photo', 'video', 'sticker', 'voice', 'audio', 'document', 'video_note', 'animation', 'contact', 'location', 'venue', 'poll'])
def handle_message(message):
    cid = message.chat.id
    now = time.time()

    if is_banned(cid):
        return

    if cid not in user_times:
        user_times[cid] = []
    user_times[cid].append(now)
    user_times[cid] = [t for t in user_times[cid] if now - t <= show_seconds]

    if len(user_times[cid]) > max_send_msg:

        bot.send_message(cid, texts['banned'])
        ban_time[cid] = now + bantime
        user_times.pop(cid, None)
        return

    if active_chats.get(cid) and message.content_type == 'text':
        prompt = message.text
        try:
            bot.send_chat_action(cid, 'typing')
            reply = ask_openai(prompt)
        except Exception as e:
            reply = f"error contacting OpenAI: {e}"
        stop_button = InlineKeyboardMarkup()
        stop_button.add(InlineKeyboardButton(texts['stop_chat'], callback_data=texts['stop_chat']))
        bot.send_chat_action(cid, 'typing')
        send_inline_auto(cid, reply, reply_markup=stop_button)
        return

    bot.send_message(cid, texts['no_command'])




logging.critical('BOT IS RUNNING...')                                      
bot.set_update_listener(listener)
bot.infinity_polling()