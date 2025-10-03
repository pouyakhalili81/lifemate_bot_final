import mysql.connector
from datetime import datetime, timedelta
from config import *
import logging


def snooze_reminder(reminder_id, minutes=15):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()

        cur.execute("SELECT REMI_TIME FROM Reminder WHERE ID = %s", (reminder_id,))
        row = cur.fetchone()
        if not row:
            print(f"Reminder {reminder_id} not found for snooze.")
            return
        old_time = row[0]  
        if isinstance(old_time, timedelta):
            base_dt = datetime.combine(datetime.today().date(), (datetime.min + old_time).time())
        else: 
            base_dt = datetime.combine(datetime.today().date(), old_time)
        new_time = (base_dt + timedelta(minutes=minutes)).time()
        sql = "UPDATE Reminder SET REMI_TIME = %s WHERE ID = %s"
        cur.execute(sql, (new_time, reminder_id))
        conn.commit()
        print(f"Reminder {reminder_id} snoozed by {minutes} minutes.")
    except Exception as e:
        print(f"Error in snooze_reminder: {e}")
    finally:
        cur.close()
        conn.close()

def show_deleted_goal(cid):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("SELECT GOAL_TITLE FROM Goal WHERE USER_ID = %s AND STATUS = 'DELETED'", (cid,))
        rows = cur.fetchall()
        logging.info(f"Deleted goals fetched for USER_ID={cid}")
        return "\n".join([row[0] for row in rows]) if rows else "nothing exists in deleted goals"
    except Exception as e:
        logging.error(f"Error in show_deleted_goal: {e}")
        return f"error ins showing deleted goals : {e}"
    finally:
        cur.close()
        conn.close()

def show_undone_goals(cid):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("SELECT GOAL_TITLE FROM Goal WHERE USER_ID = %s AND STATUS = 'UNDONE'", (cid,))
        rows = cur.fetchall()
        logging.info(f"Undone goals fetched for USER_ID={cid}")
        return "\n".join([row[0] for row in rows]) if rows else "nothing exists in undone goals"
    except Exception as e:
        logging.error(f"Error in show_undone_goals: {e}")
        return f"error in showing undone goals : {e}"
    finally:
        cur.close()
        conn.close()
def show_done_goals(cid):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("SELECT GOAL_TITLE FROM Goal WHERE USER_ID = %s AND STATUS = 'DONE'", (cid,))
        rows = cur.fetchall()
        logging.info(f"Done goals fetched for USER_ID={cid}")
        return "\n".join([row[0] for row in rows]) if rows else "no done goals exists"
    except Exception as e:
        logging.error(f"Error in show_done_goals: {e}")
        return f"⚠️error in showing done goals : {e}"
    finally:
        cur.close()
        conn.close()


def show_deleted_reminders(cid):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("""
            SELECT REMI_TEXT FROM Reminder 
            WHERE USER_ID = %s AND IS_DAILY = 0 AND IS_GOAL = 0 AND STATUS = 'DELETED'
        """, (cid,))
        rows = cur.fetchall()
        logging.info(f"Deleted reminders fetched for USER_ID={cid}")
        return "\n".join([row[0] for row in rows]) if rows else "❌ no deleted reminders exists"
    except Exception as e:
        logging.error(f"Error in show_deleted_reminders: {e}")
        return f"⚠️error in showing deleted reminders : {e}"
    finally:
        cur.close()
        conn.close()

def show_undone_reminder(cid):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("SELECT REMI_TEXT FROM Reminder WHERE USER_ID = %s AND STATUS = 'UNDONE'", (cid,))
        rows = cur.fetchall()
        logging.info(f"Undone reminders fetched for USER_ID={cid}")
        return "\n".join([row[0] for row in rows]) if rows else "no undone reminders exists"
    except Exception as e:
        logging.error(f"Error in show_undone_reminder: {e}")
        return f"⚠️error in showing undone reminder: {e}"
    finally:
        cur.close()
        conn.close()

def show_done_reminders(cid):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("SELECT REMI_TEXT FROM Reminder WHERE USER_ID = %s AND STATUS = 'DONE'", (cid,))
        rows = cur.fetchall()
        logging.info(f"Done reminders fetched for USER_ID={cid}")
        return "\n".join([row[0] for row in rows]) if rows else "no done reminders exists"
    except Exception as e:
        logging.error(f"Error in show_done_reminders: {e}")
        return f"⚠️ error in showing done reminders : {e}"
    finally:
        cur.close()
        conn.close()

def show_deleted_daily(cid):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("SELECT TASK_TEXT FROM Daily_plan WHERE USER_ID = %s AND STATUS = 'DELETED'", (cid,))
        rows = cur.fetchall()
        logging.info(f"Deleted daily plans fetched for USER_ID={cid}")
        return "\n".join([row[0] for row in rows]) if rows else "no deleted daily task exists"
    except Exception as e:
        logging.error(f"Error in show_deleted_daily: {e}")
        return f"⚠️ error in showing deleted daily : {e}"
    finally:
        cur.close()
        conn.close()
        
def show_done_daily(cid):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("SELECT TASK_TEXT FROM Daily_plan WHERE USER_ID = %s AND STATUS = 'DONE'", (cid,))
        rows = cur.fetchall()
        logging.info(f"Done daily plans fetched for USER_ID={cid}")
        return "\n".join([row[0] for row in rows]) if rows else "no done daily task exists"
    except Exception as e:
        logging.error(f"Error in show_done_daily: {e}")
        return f"error in showing done daily tasks : {e}"
    finally:
        cur.close()
        conn.close()

def show_undone_daily(cid):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("SELECT TASK_TEXT FROM Daily_plan WHERE USER_ID = %s AND STATUS = 'UNDONE'", (cid,))
        rows = cur.fetchall()
        logging.info(f"Undone daily plans fetched for USER_ID={cid}")
        return "\n".join([row[0] for row in rows]) if rows else "no undone daily tasks exists"
    except Exception as e:
        logging.error(f"Error in show_undone_daily: {e}")
        return f"error in showing undone daily tasks : {e}"
    finally:
        cur.close()
        conn.close()

def show_score_user(cid):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("SELECT SCORE FROM User WHERE USER_ID = %s", (cid,))
        rows = cur.fetchone()
        logging.info(f"SCORE HAS SHOWN FOR {cid}")
        return rows
    except Exception as e:
        logging.error(f"Error in showing score user: {e}")
        return f"error in showing score user : {e}"
    finally:
        cur.close()
        conn.close()

def show_level_user(cid):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("SELECT LEVEL FROM User WHERE USER_ID = %s", (cid,))
        rows = cur.fetchone()
        logging.info(f"LEVEL HAS SHOWN FOR {cid}")
        return rows
    except Exception as e:
        logging.error(f"Error in showing level score user: {e}")
        return f"⚠️error in shwoing level score user : {e}"
    finally:
        cur.close()
        conn.close()

def show_all_Goal(user_id,status):
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("SELECT ID, GOAL_TITLE, GOAL_TEXT, aim_date FROM Goal WHERE USER_ID = %s AND STATUS = %s ", (user_id,status))
        show = cur.fetchall()
        cur.close()
        conn.close()
        return show
    
def show_all_Goal_id(user_id, status):
    conn = mysql.connector.MySQLConnection(**config)
    cur = conn.cursor()
    cur.execute("SELECT ID FROM Goal WHERE USER_ID = %s AND STATUS = %s", (user_id, status))
    rows = cur.fetchall()
    cur.close()
    conn.close()

    goal_ids = [row[0] for row in rows]
    return goal_ids
    
def show_all_reminder_id(user_id, status):
    conn = mysql.connector.MySQLConnection(**config)
    cur = conn.cursor()
    cur.execute("SELECT ID FROM Reminder WHERE USER_ID = %s AND STATUS = %s", (user_id, status))
    rows = cur.fetchall()
    cur.close()
    conn.close()

    rem_ids = [row[0] for row in rows]
    return rem_ids
    
def show_all_daily_id(user_id, status):
    conn = mysql.connector.MySQLConnection(**config)
    cur = conn.cursor()
    cur.execute("SELECT ID FROM Daily_plan WHERE USER_ID = %s AND STATUS = %s", (user_id, status))
    rows = cur.fetchall()
    cur.close()
    conn.close()

    daily_ids = [row[0] for row in rows]
    return daily_ids

def show_all_Reminder(user_id,is_daily,is_goal,status):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("SELECT ID, REMI_TEXT, REMI_TIME,REMI_DATE FROM Reminder WHERE USER_ID = %s AND IS_DAILY = %s AND IS_GOAL = %s AND STATUS = %s", (user_id,is_daily,is_goal,status))
        return cur.fetchall()
    except Exception as f:
        print(f"Error in show_all_Reminder: {f}")
        return []
    finally:
        cur.close()
        conn.close()

def show_all_Daily_plan(user_id,status):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("""
            SELECT ID, TASK_TEXT, PLAN_TIME 
            FROM Daily_plan 
            WHERE USER_ID = %s AND STATUS = %s
            ORDER BY PLAN_TIME DESC, ID DESC
        """, (user_id,status))
        tasks = cur.fetchall()
        return tasks
    except Exception as e:
        print(f"Error in show_all_Daily_plan: {e}")
        return []
    finally:
        cur.close()
        conn.close()

def show_reminder_from_goal_id(user_id, goal_id, is_goal, is_daily):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("""
            SELECT ID FROM Reminder 
            WHERE USER_ID = %s AND GOAL_ID = %s AND IS_GOAL = %s AND IS_DAILY = %s
            ORDER BY REMI_DATE DESC, ID DESC
        """, (user_id, goal_id, is_goal, is_daily))
        tasks = cur.fetchall()
        return tasks
    except Exception as e:
        print(f"Error in show_all_reminder: {e}")
        return []
    finally:
        cur.close()
        conn.close()
def show_reminder_from_daily_id(user_id,daily_id,is_goal,is_daily):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("""
            SELECT ID FROM Reminder 
            WHERE USER_ID = %s AND DAILY_ID = %s AND IS_GOAL = %s AND IS_DAILY = %s
            ORDER BY REMI_DATE DESC, ID DESC
        """, (user_id, daily_id, is_goal, is_daily))
        tasks = cur.fetchall()
        return tasks
    except Exception as e:
        print(f"Error in show_all_reminder: {e}")
        return []
    finally:
        cur.close()
        conn.close()
def show_user_data(user_id):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("""
            SELECT USERNAME, FULLNAME, GENDER, AGE, NUMBER, CITY, SCORE, LEVEL, SHARED_PERSON,LAST_UPDATE
            FROM User 
            WHERE ID = %s
        """, (user_id,))
        
        data = cur.fetchone()  
        return data
    except Exception as e:
        print(f'Error in get data : {e}')
        return None
    finally:
        if cur: cur.close()
        if conn: conn.close()
def get_daily_id(rid):
    try:
        conn = mysql.connector.MySQLConnection(**config)

        cur = conn.cursor()
        cur.execute("""
                SELECT DAILY_ID FROM Reminder WHERE ID = %s
                    """,(rid,))
        data = cur.fetchone()
        if data:
            return data[0]
    except Exception as e:
        print(f'error in get daily id from reminder' , e)
        return None
    finally:
        cur.close()
        conn.close()

def get_goal_id(rid):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("""
                SELECT GOAL_ID FROM Reminder WHERE ID = %s
                    """,(rid,))
        data = cur.fetchone()
        if data:
            return data[0]
    except Exception as e:
        print(f'error in get goal id from reminder' , e)
        return None
    finally:
        cur.close()
        conn.close()


def is_user_exists(cid):
    conn = mysql.connector.connect(**config)
    cur = conn.cursor()
    
    query = "SELECT 1 FROM user WHERE ID = %s"
    cur.execute(query, (cid,))
    exists = cur.fetchone() is not None

    cur.close()
    conn.close()
    return exists

def check_gender(user_id):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor(dictionary=True)

        cur.execute("""
            SELECT GENDER
            FROM User
            WHERE ID = %s
        """, (user_id,))
        
        user = cur.fetchone()
        if not user:  
            return False 

        if user["GENDER"] is None :
            return False  
        return True 
    except Exception as e:
        print(f"Error in is_user_extra_data_complete: {e}")
        return False
    finally:
        cur.close()
        conn.close()


def check_city(user_id):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor(dictionary=True)

        cur.execute("""
            SELECT CITY
            FROM User
            WHERE ID = %s
        """, (user_id,))
        
        user = cur.fetchone()
        if not user:  
            return False 

        if user["CITY"] is None :
            return False  
        return True 
    except Exception as e:
        print(f"Error in check user: {e}")
        return False
    finally:
        cur.close()
        conn.close()

def check_number(user_id):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor(dictionary=True)

        cur.execute("""
            SELECT NUMBER
            FROM User
            WHERE ID = %s
        """, (user_id,))
        
        user = cur.fetchone()
        if not user:  
            return False 

        if user["NUMBER"] is None :
            return False  
        return True 
    except Exception as e:
        print(f"Error in check_number: {e}")
        return False
    finally:
        cur.close()
        conn.close()

def get_remind(date, time):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cursor = conn.cursor(dictionary=True)

        hh_mm = time[:5] 
        query = """
            SELECT ID, USER_ID, REMI_TEXT, REMI_TIME, REMI_DATE, IS_DAILY, IS_GOAL
            FROM Reminder
            WHERE REMI_DATE = %s
            AND LEFT(REMI_TIME,5) = %s
        """
        cursor.execute(query, (date, hh_mm))
        data = cursor.fetchall()
        return data
    except mysql.connector.Error as e:
        logging.error(f"Database error in get_remind: {e}")
        return []
    finally:
        cursor.close()
        conn.close()


def get_motive(time):
    try:
        conn = mysql.connector.connect(**config)
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT USER_ID FROM Motive WHERE LEFT(SEND_TIME,5) = %s", (time,))
        data = cur.fetchall()
        if data:
           user_ids = []
           for row in data:
                user_ids.append(row["USER_ID"])
           return user_ids
        else:
            return None
    except Exception as e:
        print("DB Error:", e)
        return None
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def get_cid_motive():
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("SELECT USER_ID FROM Motive")
        data = cur.fetchall()
        user_ids = []             
        if data:                  
            for row in data:      
                user_ids.append(row[0])  
        return user_ids            

    except Exception as e:
        print("DB Error in get_cid_motive:", e)
        return []
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def time_motive(cid):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("SELECT SEND_TIME FROM Motive WHERE USER_ID = %s",(cid,))
        data = cur.fetchone()             
        return data[0]            

    except Exception as e:
        print("DB Error in get_send_time:", e)
        return []
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()


def daily_remind(reminder_id):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("SELECT REMI_DATE FROM Reminder WHERE ID=%s", (reminder_id,))
        result = cur.fetchone()
        if result:
            old_date = result[0]
            new_date = old_date + datetime.timedelta(days=1)
            cur.execute("UPDATE Reminder SET REMI_DATE=%s WHERE ID=%s", (new_date, reminder_id))
            conn.commit()
    finally:
        cur.close()
        conn.close()

def all_done_goal(user_id):
    try:
        conn = mysql.connector.connect(**config)
        cur = conn.cursor()
        cur.execute("""
            SELECT GOAL_TITLE 
            FROM GOAL 
            WHERE USER_ID = %s AND STATUS = 'DONE'
                    """,(user_id,))
        data = cur.fetchall()
        titles = []
        for i in data:
            titles.append(i[0])
        return titles

    except mysql.connector.Error as e:
        print("Error in getting done goals:", e)
        return []
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def id_done_goal(user_id):
    try:
        conn = mysql.connector.connect(**config)
        cur = conn.cursor()
        cur.execute("""
            SELECT ID
            FROM GOAL 
            WHERE USER_ID = %s AND STATUS = 'DONE'
                    """,(user_id,))
        data = cur.fetchall()
        titles = []
        for i in data:
            titles.append(i[0])
        return titles

    except mysql.connector.Error as e:
        print("Error in getting done goals:", e)
        return []
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def all_done_reminder(user_id):
    try:
        conn = mysql.connector.connect(**config)
        cur = conn.cursor()
        cur.execute("""
            SELECT REMI_TEXT
            FROM REMINDER
            WHERE USER_ID = %s AND IS_DAILY = FALSE AND IS_GOAL = FALSE AND STATUS = 'DONE'
                    """,(user_id,))
        data = cur.fetchall()
        titles = []
        for i in data:
            titles.append(i[0])
        return titles

    except mysql.connector.Error as e:
        print("Error in getting done reminders:", e)
        return []
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()
def id_done_reminder(user_id):
    try:
        conn = mysql.connector.connect(**config)
        cur = conn.cursor()
        cur.execute("""
            SELECT ID
            FROM REMINDER
            WHERE USER_ID = %s AND IS_DAILY = FALSE AND IS_GOAL = FALSE AND STATUS = 'DONE'
                    """,(user_id,))
        data = cur.fetchall()
        titles = []
        for i in data:
            titles.append(i[0])
        return titles
    except mysql.connector.Error as e:
        logging.critical("Error in getting done reminders:", e)
        return []
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()
def all_done_daily(user_id):
    try:
        conn = mysql.connector.connect(**config)
        cur = conn.cursor()
        cur.execute("""
            SELECT TASK_TEXT
            FROM DAILY_PLAN
            WHERE USER_ID = %s AND STATUS = 'DONE'
                    """,(user_id,))
        data = cur.fetchall()
        titles = []
        for i in data:
            titles.append(i[0])
        return titles

    except mysql.connector.Error as e:
        print("Error in getting done reminders:", e)
        return []
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def id_done_daily(user_id):
    try:
        conn = mysql.connector.connect(**config)
        cur = conn.cursor()
        cur.execute("""
            SELECT ID
            FROM DAILY_PLAN
            WHERE USER_ID = %s AND STATUS = 'DONE'
                    """,(user_id,))
        data = cur.fetchall()
        titles = []
        for i in data:
            titles.append(i[0])
        return titles

    except mysql.connector.Error as e:
        print("Error in getting done reminders:", e)
        return []
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def get_score_goal(user_id,id):
    try:
        conn = mysql.connector.connect(**config)
        cur = conn.cursor()
        cur.execute("""
            SELECT ALL_SCORE
            FROM SCORE_LOG
            WHERE USER_ID = %s AND GOAL_ID = %s
                    """,(user_id,id))
        data = cur.fetchall()
        titles = []
        for i in data:
            titles.append(i[0])
        return titles

    except mysql.connector.Error as e:
        print("Error in getting done reminders:", e)
        return []
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def get_score_reminder(user_id,id):
    try:
        conn = mysql.connector.connect(**config)
        cur = conn.cursor()
        cur.execute("""
            SELECT ALL_SCORE
            FROM SCORE_LOG
            WHERE USER_ID = %s AND REMINDER_ID = %s
                    """,(user_id,id))
        data = cur.fetchall()
        titles = []
        for i in data:
            titles.append(i[0])
        return titles

    except mysql.connector.Error as e:
        print("Error in getting done reminders:", e)
        return []
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def get_score_daily(user_id,id):
    try:
        conn = mysql.connector.connect(**config)
        cur = conn.cursor()
        cur.execute("""
            SELECT ALL_SCORE
            FROM SCORE_LOG
            WHERE USER_ID = %s AND DAILY_ID = %s
                    """,(user_id,id))
        data = cur.fetchall()
        titles = []
        for i in data:
            titles.append(i[0])
        return titles

    except mysql.connector.Error as e:
        print("Error in getting done reminders:", e)
        return []
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def show_tasks_goal(cid):
    try:
        conn = mysql.connector.connect(**config)
        cur = conn.cursor()
        cur.execute("""
            SELECT ID ,GOAL_TITLE, AIM_DATE, CREATED_TIME, STATUS
            FROM Goal 
            WHERE USER_ID = %s
        """, (cid,))
        data = cur.fetchall()
        return data 
    except Exception as e:
        print(f"Error getting task goal: {e}")
        return []
    finally:
        cur.close()
        conn.close()

def show_tasks_reminder(cid):
    try:
        conn = mysql.connector.connect(**config)
        cur = conn.cursor()
        cur.execute("""
            SELECT ID ,REMI_TEXT, REMI_DATE, REMI_TIME, STATUS
            FROM Reminder 
            WHERE USER_ID = %s AND IS_DAILY = FALSE AND IS_GOAL = FALSE
        """, (cid,))
        data = cur.fetchall()
        return data 
    except Exception as e:
        print(f"Error getting task reminders: {e}")
        return []
    finally:
        cur.close()
        conn.close()


def show_tasks_daily(cid):
    try:
        conn = mysql.connector.connect(**config)
        cur = conn.cursor()
        cur.execute("""
            SELECT ID ,TASK_TEXT, PLAN_TIME, CREATED_TIME, STATUS
            FROM Daily_plan 
            WHERE USER_ID = %s
        """, (cid,))
        data = cur.fetchall()
        return data 
    except Exception as e:
        print(f"Error getting task daily: {e}")
        return []
    finally:
        cur.close()
        conn.close()
def get_score_goal(cid,goal_id):
    try:
        conn = mysql.connector.connect(**config)
        cur = conn.cursor()
        cur.execute("""
            SELECT SCORE_GOAL from Score_log 
            WHERE USER_ID = %s AND IS_GOAL = TRUE AND GOAL_ID = %s
        """, (cid,goal_id))
        data = cur.fetchall()
        return data 
    except Exception as e:
        print(f"Error getting task daily: {e}")
        return []
    finally:
        cur.close()
        conn.close()

def get_score_reminder(cid, reminder_id):
    try:
        conn = mysql.connector.connect(**config)
        cur = conn.cursor()
        cur.execute("""
            SELECT SCORE_REMIND FROM Score_log
            WHERE USER_ID = %s AND IS_REMINDER = TRUE AND REMINDER_ID = %s
        """, (cid, reminder_id))
        data = cur.fetchall()
        return data
    except Exception as e:
        print(f"Error getting score reminder: {e}")
        return []
    finally:
        cur.close()
        conn.close()

def get_score_daily(cid, daily_id):
    try:
        conn = mysql.connector.connect(**config)
        cur = conn.cursor()
        cur.execute("""
            SELECT SCORE_DAILY FROM Score_log
            WHERE USER_ID = %s AND IS_DAILY = TRUE AND DAILY_ID = %s
        """, (cid, daily_id))
        data = cur.fetchall()
        return data
    except Exception as e:
        print(f"Error getting score daily: {e}")
        return []
    finally:
        cur.close()
        conn.close()

def get_active_goals():
    try:
        conn = mysql.connector.connect(**config)
        cur = conn.cursor(dictionary=True) 
        cur.execute("""
            SELECT ID, USER_ID, GOAL_TITLE, GOAL_TEXT, AIM_DATE, STATUS, CREATED_TIME, LAST_UPDATE
            FROM Goal
            WHERE STATUS = 'ACTIVE'
        """)
        data = cur.fetchall()
        return data
    except Exception as e:
        print(f"Error fetching active goals: {e}")
        return []
    finally:
        cur.close()
        conn.close()