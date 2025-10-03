import mysql.connector
from datetime import datetime, timedelta
from config import *
import logging

# ---------- INSERT FUNCTIONS ----------

def insert_data_User(ID, username, fullname,gender, age, number , city):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO User (ID, USERNAME, FULLNAME,GENDER, AGE, NUMBER , CITY)
            VALUES (%s, %s, %s, %s,%s,%s,%s);
        """, (ID, username, fullname,gender, age,number,city))
        conn.commit()
        print(f'User added: {(ID, username, fullname, age,number,city)}')
    except Exception as f:
        print(f"Error in insert_data_User: {f}")
    finally:
        cur.close()
        conn.close()

def insert_data_Goal(user_id, goal_title, goal_text,aim_date):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO goal (USER_ID, GOAL_TITLE, GOAL_TEXT,AIM_DATE)
            VALUES (%s, %s, %s,%s);
        """, (user_id, goal_title, goal_text,aim_date))
        conn.commit()
        last_id = cur.lastrowid
        print(f"Goal inserted with ID: {last_id}")
        return last_id
    except Exception as e:
        print(f"Error in insert_data_Goal: {e}")
    finally:
        cur.close()
        conn.close()



def insert_data_Reminder(user_id, remi_text, remi_time, remi_date,goal_id=None ,daily_id= None,is_daily=False,is_goal =False):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO Reminder (USER_ID, REMI_TEXT, REMI_TIME,REMI_DATE,GOAL_ID,DAILY_ID,  IS_DAILY,IS_GOAL)
            VALUES (%s, %s, %s, %s, %s, %s,%s,%s);
        """, (user_id, remi_text, remi_time, remi_date,goal_id,daily_id,is_daily,is_goal))
        conn.commit()
        return cur.lastrowid
    except Exception as e:
        print(f"Error in insert_data_Reminder: {e}")
        return None
    finally:
        cur.close()
        conn.close()

def insert_data_daily_plan(user_id, task_text, plan_time):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO Daily_plan (USER_ID, TASK_TEXT, PLAN_TIME)
            VALUES (%s, %s, %s);
        """, (user_id, task_text, plan_time))
        conn.commit()
        return cur.lastrowid
    except Exception as e:
        print(f"Error in insert_data_daily_plan: {e}")
        return None
    finally:
        cur.close()
        conn.close()
def insert_to_motive(user_id,send_time=None):
    conn = mysql.connector.MySQLConnection(**config)
    cur = conn.cursor()
    cur.execute("""
                INSERT INTO Motive (USER_ID,SEND_TIME)
                VALUES (%s,%s)
                """,(user_id,send_time))
    conn.commit()
    cur.close()
    conn.close()
    
def insert_score_log(user_id, goal_id=None, reminder_id=None, daily_id=None, 
                     score_goal=0, score_remind=0, score_daily=0, is_goal=False, is_reminder=False, is_daily=False,staus = None,):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO Score_log 
            (USER_ID, GOAL_ID, REMINDER_ID, DAILY_ID, SCORE_GOAL, SCORE_REMIND, SCORE_DAILY, IS_GOAL, IS_REMINDER, IS_DAILY,STATUS)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s,%s)
        """, (user_id, goal_id, reminder_id, daily_id, score_goal, score_remind, score_daily, is_goal, is_reminder, is_daily,staus))

        conn.commit()
        print("insert to score log done")

    except Exception as e:
        print("error in inserting data", e)
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

# ---------- UPDATE FUNCTIONS ----------
def update_user_data(user_id,fullname,username,age,number,gender,city,last_update):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()

        update_fields = []
        values = []

        if fullname is not None:
            update_fields.append("FULLNAME = %s")
            values.append(fullname)
        if username is not None:
            update_fields.append("USERNAME = %s")
            values.append(username)
        if age is not None:
            update_fields.append("AGE = %s")
            values.append(age)
        if number is not None:
            update_fields.append("NUMBER = %s")
            values.append(number)
        if gender is not None:
            update_fields.append("GENDER = %s")
            values.append(gender)
        if city is not None :
            update_fields.append('CITY = %s')
            values.append(city)
        if last_update is not None:
            update_fields.append("LAST_UPDATE = %s")
            values.append(last_update)

       
        if not update_fields:
            print("No fields to update.")
            return

        values.append(user_id)
        sql = f"UPDATE User SET {', '.join(update_fields)} WHERE ID = %s"
        cur.execute(sql, tuple(values))
        conn.commit()
        print(f"User data {user_id} updated.")
    except Exception as e:
        print(f"Error in update_data_User: {e}")
    finally:
        cur.close()
        conn.close()

def update_data_Goal(goal_id, goal_title=None, goal_text=None, status=None, aim_date=None, last_update=None):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        update_fields = []
        values = []
        if goal_title is not None:
            update_fields.append("GOAL_TITLE = %s")
            values.append(goal_title)
        if goal_text is not None:
            update_fields.append("GOAL_TEXT = %s")
            values.append(goal_text)
        if status is not None:
            update_fields.append("STATUS = %s")
            values.append(status)
        if aim_date is not None:
            update_fields.append("AIM_DATE = %s")
            values.append(aim_date)
        if last_update is not None:
            update_fields.append("LAST_UPDATE = %s")
            values.append(last_update)

        values.append(goal_id)

        sql = f"UPDATE Goal SET {', '.join(update_fields)} WHERE ID = %s"
        cur.execute(sql, tuple(values))
        conn.commit()
        print(f"Goal {goal_id} updated.")
    except Exception as f:
        print(f"Error in update_data_Goal: {f}")
    finally:
        cur.close()
        conn.close()

def update_data_Reminder(reminder_id, remi_date,status, goal_id=None,daily_id = None, remi_text=None, remi_time=None,is_daily = None,is_goal = None, last_update=None):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        update_fields = []
        values = []

        if remi_text is not None:
            update_fields.append("REMI_TEXT = %s")
            values.append(remi_text)
        if remi_time is not None:
            update_fields.append("REMI_TIME = %s")
            values.append(remi_time)
        if remi_date is not None:
            update_fields.append("REMI_DATE = %s")
            values.append(remi_date)
        if status is not None:
            update_fields.append("STATUS = %s")
            values.append(status)
        if goal_id is not None:
            update_fields.append("GOAL_ID = %s")
            values.append(goal_id)
        if daily_id is not None:
            update_fields.append("DAILY_ID = %s")
        if is_daily is not None:
            update_fields.append("IS_DAILY = %s")
            values.append(is_daily)
        if is_daily is not None:
            update_fields.append("IS_GOAL = %s")
            values.append(is_goal)
        if last_update is not None:
            update_fields.append("LAST_UPDATE = %s")
            values.append(last_update)

        if not update_fields:
            print("Nothing to update in Reminder.")
            return

        values.append(reminder_id)
        sql = f"UPDATE Reminder SET {', '.join(update_fields)} WHERE ID = %s"
        cur.execute(sql, tuple(values))
        conn.commit()
        print(f"Reminder {reminder_id} updated.")
    except Exception as f:
        print(f"Error in update_data_Reminder: {f}")
    finally:
        cur.close()
        conn.close()
    
def update_data_DailyPlan(plan_id, plan_time=None, task_text=None, status=None, last_update=None):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()

        update_fields = []
        values = []

        if plan_time is not None:
            update_fields.append("plan_time = %s")
            values.append(plan_time)
        if task_text is not None:
            update_fields.append("TASK_TEXT = %s")
            values.append(task_text)
        if status is not None:
            update_fields.append("STATUS = %s")
            values.append(status)
        if last_update is not None:
            update_fields.append("LAST_UPDATE = %s")
            values.append(last_update)

       
        if not update_fields:
            print("No fields to update.")
            return

        values.append(plan_id)
        sql = f"UPDATE Daily_plan SET {', '.join(update_fields)} WHERE ID = %s"
        cur.execute(sql, tuple(values))
        conn.commit()
        print(f"Daily_plan {plan_id} updated.")
    except Exception as e:
        print(f"Error in update_data_Daily_plan: {e}")
    finally:
        cur.close()
        conn.close()
def update_motive(user_id, new_send_time):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute(
            "UPDATE Motive SET SEND_TIME = %s WHERE USER_ID = %s",
            (new_send_time, user_id)
        )
        conn.commit()
        print(f"User {user_id} motive updated.")
    except Exception as e:
        print(f"Error in update_motive: {e}")
    finally:
        cur.close()
        conn.close()

def update_score_todate(user_id):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()  
        cur.execute("""
                    SELECT SUM(SCORE_GOAL + SCORE_REMIND + SCORE_DAILY)
                    FROM Score_log
                    WHERE USER_ID = %s
                """, (user_id,))
        result = cur.fetchone()
        total_score = result[0] if result[0] is not None else 0
        cur.execute("""
            UPDATE User
            SET SCORE = %s
            WHERE ID = %s
        """, (total_score, user_id))
        conn.commit()
    except Exception as e:
        print("rror in setting score", e)
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()


# ---------- DELETE FUNCTIONS ----------
def set_field_null_user(user_id, field):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()

        allowed_fields = ["USERNAME", "GENDER", "CITY", "NUMBER","FULLNAME","AGE"] 
        if field not in allowed_fields:
            print(f"Field {field} is not allowed to be set NULL.")
            return

        sql = f"UPDATE User SET {field} = NULL WHERE ID = %s"
        cur.execute(sql, (user_id,))
        conn.commit()
        print(f"{field} for user {user_id} set to NULL successfully.")
    except Exception as e:
        print(f"Error in set_field_null_user: {e}")
    finally:
        if cur: cur.close()
        if conn: conn.close()

def delete_from_User(user_id):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("DELETE FROM User WHERE ID = %s", (user_id,))
        conn.commit()
        print(f"User {user_id} deleted.")
    except Exception as e:
        print(f"Error in delete_from_User: {e}")
    finally:
        cur.close()
        conn.close()

def delete_motive(user_id):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("DELETE FROM Motive WHERE USER_ID = %s", (user_id,))
        conn.commit()
        print(f"User {user_id} deleted from motive.")
    except Exception as e:
        print(f"Error in delete_from_Motive: {e}")
    finally:
        cur.close()
        conn.close()
    

def add_score_for_completion(user_id, change_score, reason, goal_id=None, reminder_id=None):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO Score_log (USER_ID, GOAL_ID, REMINDER_ID, CHANGE_SCORE, 
                                   SCORE_REASON, SOURCE_TYPE)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (user_id, goal_id, reminder_id, change_score, reason, 
              'GOAL' if goal_id else 'REMINDER' if reminder_id else 'DAILY_PLAN'))

        cur.execute("""
            UPDATE User SET SCORE = SCORE + %s WHERE ID = %s
        """, (change_score, user_id))

        conn.commit()
        print(f"Added {change_score} points to user {user_id} for {reason}")

    except Exception as e:
        print(f"Error in add_score_for_completion: {e}")
    finally:
        cur.close()
        conn.close()

    
def update_score(user_id, change, reason="system", goal_id=None, reminder_id=None):
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()
        cur.execute("UPDATE User SET SCORE = SCORE + %s WHERE ID = %s", (change, user_id))
        cur.execute("UPDATE Result SET ALL_SCORES = ALL_SCORES + %s WHERE USER_ID = %s", (change, user_id))
        cur.execute("""
            INSERT INTO Score_log (USER_ID, GOAL_ID, REMINDER_ID, CHANGE_SCORE, SCORE_REASON, SOURCE_TYPE)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (user_id, goal_id, reminder_id, change, reason, "SYSTEM"))

        conn.commit()
        print(f"✅ User {user_id} score updated by {change} points.")
    except Exception as e:
        print("DB Error in update_score:", e)
    finally:
        cur.close()
        conn.close()


def add_share_person(user_id):
    try:
        conn = mysql.connector.connect(**config)
        cur = conn.cursor()
        cur.execute("UPDATE User SET SHARED_PERSON = COALESCE(SHARED_PERSON, 0) + 1 WHERE ID = %s", (user_id,))
        conn.commit()
    except Exception as e:
        print(f"Error updating SHARED_PERSON: {e}")
    finally:
        cur.close()
        conn.close()

def update_goal_followup(goal_id):
    try:
        conn = mysql.connector.connect(**config)
        cur = conn.cursor()
        cur.execute("""
            UPDATE Goal
            SET LAST_UPDATE = NOW()
            WHERE ID = %s
        """, (goal_id,))
        conn.commit()
    except Exception as e:
        print(f"Error updating followup: {e}")
    finally:
        cur.close()
        conn.close()
