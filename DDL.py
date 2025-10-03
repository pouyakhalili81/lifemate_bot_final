import mysql.connector
from config import *

def create_n_drop_database(db_name):
    conn = mysql.connector.MySQLConnection(user=config['user'], password=config['password'], host=config['host'])
    cur = conn.cursor()
    cur.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
    conn.commit()
    cur.close()
    conn.close()
    print(f"Database '{db_name}' has been created!")

def create_table_User():
    conn = mysql.connector.connect(**config)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS User (
            ID BIGINT PRIMARY KEY,
            USERNAME VARCHAR(100) DEFAULT NULL,
            FULLNAME VARCHAR(100) DEFAULT NULL,
            GENDER ENUM('MALE','FEMALE') DEFAULT NULL,
            AGE INT DEFAULT NULL,
            NUMBER BIGINT DEFAULT NULL,
            CITY VARCHAR(50) DEFAULT NULL,
            SCORE INT DEFAULT 0,
            LEVEL ENUM('BEGINNER', 'INTERMEDIATE', 'PROFESSIONAL') DEFAULT 'BEGINNER',
            SHARED_PERSON INT DEFAULT 0,
            JOIN_DATE DATETIME DEFAULT CURRENT_TIMESTAMP,
            LAST_ACTIVE DATETIME,
            LAST_UPDATE DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        )
    """)
    cur.execute("DROP TRIGGER IF EXISTS set_level_after_insert")
    cur.execute("""
        CREATE TRIGGER set_level_after_insert
        BEFORE INSERT ON User
        FOR EACH ROW
        BEGIN
            IF NEW.SCORE >= 100 THEN
                SET NEW.LEVEL = 'PROFESSIONAL';
            ELSEIF NEW.SCORE >= 50 THEN
                SET NEW.LEVEL = 'INTERMEDIATE';
            ELSE
                SET NEW.LEVEL = 'BEGINNER';
            END IF;
        END;
    """)
    cur.execute("DROP TRIGGER IF EXISTS set_level_after_update")
    cur.execute("""
        CREATE TRIGGER set_level_after_update
        BEFORE UPDATE ON User
        FOR EACH ROW
        BEGIN
            IF NEW.SCORE >= 100 THEN
                SET NEW.LEVEL = 'PROFESSIONAL';
            ELSEIF NEW.SCORE >= 50 THEN
                SET NEW.LEVEL = 'INTERMEDIATE';
            ELSE
                SET NEW.LEVEL = 'BEGINNER';
            END IF;
        END;
    """)
    conn.commit()
    cur.close()
    conn.close()
    print("Table User and triggers created successfully.")

def create_table_Goal(): 
    conn = mysql.connector.MySQLConnection(**config)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS Goal (
            ID INT PRIMARY KEY AUTO_INCREMENT,
            USER_ID BIGINT NOT NULL,
            GOAL_TITLE VARCHAR(255) NOT NULL,
            GOAL_TEXT VARCHAR(500) NOT NULL,    
            AIM_DATE DATE NOT NULL,
            STATUS ENUM("ACTIVE","DONE","UNDONE","DELETED") DEFAULT "ACTIVE",
            CREATED_TIME DATETIME DEFAULT CURRENT_TIMESTAMP,
            LAST_UPDATE DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (USER_ID) REFERENCES User(ID) ON DELETE CASCADE
        )
    """)
    conn.commit()
    cur.close()
    conn.close()

def create_table_Reminder(): 
    conn = mysql.connector.MySQLConnection(**config)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS Reminder (
            ID INT PRIMARY KEY AUTO_INCREMENT,
            USER_ID BIGINT NOT NULL,
            REMI_TEXT VARCHAR(500) NOT NULL,
            GOAL_ID INT DEFAULT NULL,
            DAILY_ID INT DEFAULT NULL,
            REMI_TIME TIME NOT NULL,
            REMI_DATE DATE NOT NULL,
            IS_DAILY BOOLEAN DEFAULT FALSE,
            IS_GOAL BOOLEAN DEFAULT FALSE,
            STATUS ENUM("ACTIVE","DONE","UNDONE","DELETED") DEFAULT "ACTIVE",
            ORDER_TIME DATETIME DEFAULT CURRENT_TIMESTAMP,
            LAST_UPDATE DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (USER_ID) REFERENCES User(ID) ON DELETE CASCADE,
            FOREIGN KEY (GOAL_ID) REFERENCES Goal(ID) ON DELETE CASCADE
        )
    """)
    conn.commit()
    cur.close()
    conn.close()

def create_table_Daily_plan(): 
    conn = mysql.connector.MySQLConnection(**config)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS Daily_plan (
            ID INT PRIMARY KEY AUTO_INCREMENT,
            USER_ID BIGINT NOT NULL,
            TASK_TEXT VARCHAR(300) NOT NULL,
            PLAN_TIME TIME NOT NULL, 
            STATUS ENUM("ACTIVE","DELETED") DEFAULT "ACTIVE",
            CREATED_TIME DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (USER_ID) REFERENCES User(ID) ON DELETE CASCADE
        )
    """)
    conn.commit()
    cur.close()
    conn.close()

def create_table_Motive(): 
    conn = mysql.connector.MySQLConnection(**config)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS Motive (
            USER_ID BIGINT NOT NULL,
            SEND_TIME TIME NOT NULL,
            FOREIGN KEY (USER_ID) REFERENCES User(ID) ON DELETE CASCADE
        )
    """)
    conn.commit()
    cur.close()
    conn.close()

import mysql.connector

def create_table_score_log():
    try:
        conn = mysql.connector.MySQLConnection(**config)
        cur = conn.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS Score_log (
                ID INT PRIMARY KEY AUTO_INCREMENT,
                USER_ID BIGINT NOT NULL,
                GOAL_ID INT DEFAULT NULL,
                REMINDER_ID INT DEFAULT NULL,
                DAILY_ID INT DEFAULT NULL,
                IS_GOAL BOOLEAN DEFAULT FALSE,
                IS_REMINDER BOOLEAN DEFAULT FALSE,
                IS_DAILY BOOLEAN DEFAULT FALSE,
                SCORE_GOAL INT DEFAULT 0,
                SCORE_REMIND INT DEFAULT 0,
                SCORE_DAILY INT DEFAULT 0,
                ALL_SCORE INT AS (
                    COALESCE(SCORE_GOAL, 0) + 
                    COALESCE(SCORE_REMIND, 0) + 
                    COALESCE(SCORE_DAILY, 0)
                ) STORED,
                STATUS ENUM("ACTIVE","DONE","UNDONE","DELETED") DEFAULT "ACTIVE",
                SCORE_TIME DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (USER_ID) REFERENCES User(ID) ON DELETE CASCADE
            )
        """)

        cur.execute("DROP TRIGGER IF EXISTS score_log_after_insert;")
        cur.execute("DROP TRIGGER IF EXISTS score_log_after_update;")
        cur.execute("DROP TRIGGER IF EXISTS score_log_after_delete;")

        cur.execute("""
            CREATE TRIGGER score_log_after_insert 
            AFTER INSERT ON Score_log
            FOR EACH ROW
            BEGIN
                UPDATE User 
                SET SCORE = SCORE + NEW.ALL_SCORE 
                WHERE ID = NEW.USER_ID;
            END;
        """)

        cur.execute("""
            CREATE TRIGGER score_log_after_update 
            AFTER UPDATE ON Score_log
            FOR EACH ROW
            BEGIN
                UPDATE User 
                SET SCORE = SCORE - OLD.ALL_SCORE + NEW.ALL_SCORE
                WHERE ID = NEW.USER_ID;
            END;
        """)

        cur.execute("""
            CREATE TRIGGER score_log_after_delete 
            AFTER DELETE ON Score_log
            FOR EACH ROW
            BEGIN
                UPDATE User 
                SET SCORE = SCORE - OLD.ALL_SCORE 
                WHERE ID = OLD.USER_ID;
            END;
        """)
        conn.commit()
        print("triggers and tables created")

    except Exception as e:
        print("error in create triggers and tables", e)

    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()


def create_all_tables():
    create_n_drop_database(databasename)
    create_table_User()
    create_table_Goal()
    create_table_Reminder()
    create_table_score_log()
    create_table_Daily_plan()
    create_table_Motive()

create_all_tables()
