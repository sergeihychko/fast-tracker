import sqlite3
from unittest.util import sorted_list_difference
import data_load
import ftdataclasses
import numpy as np

def init():

    sql_statements = [
        """CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY, 
                user_name text NOT NULL,
                email text NOT NULL,
                password TEXT NOT NULL
            );""",

        """CREATE TABLE IF NOT EXISTS days (
                id INTEGER PRIMARY KEY, 
                name text NOT NULL, 
                user_id INTEGER NOT NULL, 
                actual_date DATE,
                meal1 INT,
                meal2 INT,
                meal3 INT,
                meal4 INT,
                meal5 INT,
                FOREIGN KEY (meal1) REFERENCES foodstuffs (id),
                FOREIGN KEY (meal2) REFERENCES foodstuffs (id),
                FOREIGN KEY (meal3) REFERENCES foodstuffs (id),
                FOREIGN KEY (meal4) REFERENCES foodstuffs (id),
                FOREIGN KEY (meal5) REFERENCES foodstuffs (id),
                FOREIGN KEY (user_id) REFERENCES user (id)
            );""",

        """CREATE TABLE IF NOT EXISTS foodstuffs (
            id INTEGER PRIMARY KEY, 
            description TEXT NOT NULL,
            serving TEXT NOT NULL, 
            calories INT, 
            carbs INT NOT NULL, 
            protein INT NOT NULL, 
            fiber INT NOT NULL,
            fat INT NOT NULL
        );""",

        """CREATE TABLE IF NOT EXISTS meals (
            id INTEGER, 
            foodstuff_id text,
            FOREIGN KEY (foodstuff_id) REFERENCES foodstuffs (id)
        );""",

        """CREATE TABLE IF NOT EXISTS bp (
                    id INTEGER PRIMARY KEY, 
                    actual_date DATE,
                    systolic text,
                    diastolic text,
                    user_id INTEGER NOT NULL, 
                    FOREIGN KEY (user_id) REFERENCES users (id)
                );""",

        """CREATE TABLE IF NOT EXISTS heartrate (
                    id INTEGER PRIMARY KEY, 
                    actual_date DATE,
                    rate text,
                    user_id INTEGER NOT NULL, 
                    FOREIGN KEY (user_id) REFERENCES users (id)
                );""",
    ]

    # create a database connection
    try:
        with sqlite3.connect('../data/fast-tracker.db') as conn:
            # create a cursor
            cursor = conn.cursor()

            # execute statements
            for statement in sql_statements:
                cursor.execute(statement)

            # commit the changes
            conn.commit()

            print("Tables created successfully.")
    except sqlite3.OperationalError as e:
        print("Failed to create tables:", e)

def create_user():

    # create a database connection
    try:
        with sqlite3.connect('../data/fast-tracker.db') as conn:
            # create a cursor
            cursor = conn.cursor()

            users_data = [
                (1, 'Test_user', 'test_user@example.com', 'test_password'),
                (2, 'Mobile_user', 'mobile_user@example.com', 'mobile_password')
            ]
            cursor.executemany("INSERT INTO users (id, user_name, email, password) VALUES (?, ?, ?, ?)", users_data)

            # commit the changes
            conn.commit()

            print("USER table updated successfully.")
    except sqlite3.OperationalError as e:
        print("Failed to update user table:", e)

def create_test_data():
    data_load.create_test_data()

def check_login(username, password):

            # create a database connection
            try:
                with sqlite3.connect('../data/fast-tracker.db') as conn:
                    # create a cursor
                    cursor = conn.cursor()
                    userid = 0

                    # Parameterized query using ? placeholder
                    cursor.execute("SELECT id, user_name, password FROM users WHERE user_name = ? AND password = ?", (username, password))
                    row = cursor.fetchone()
                    if row:
                        userid = row[0]

                    return userid

            except sqlite3.OperationalError as e:
                print("Error finding user:", e)

def get_day_entry(day_id):
    # create a database connection
    val1 = str(day_id)
    try:
        with sqlite3.connect('../data/fast-tracker.db') as conn:
            # create a cursor
            cursor = conn.cursor()

            # Parameterized query using ? placeholder
            cursor.execute("SELECT * FROM days WHERE days.id = ?", (val1, ))
            rows = cursor.fetchone()
            if rows:
                #print("get_day_entry : " + str(rows))
                return rows

    except sqlite3.OperationalError as e:
        print("Error finding day data : ", e)

def get_user_data(user_id, limit):
    # create a database connection
    try:
        with sqlite3.connect('../data/fast-tracker.db') as conn:
            # create a cursor
            cursor = conn.cursor()

            # Parameterized query using ? placeholder
            cursor.execute("SELECT * FROM days WHERE days.user_id = ? ORDER BY id DESC LIMIT ?", (user_id, limit))
            rows = cursor.fetchall()
            if rows:
                #print("Found rows:", rows)
                return rows

    except sqlite3.OperationalError as e:
        print("Error finding user:", e)


def get_days_detail(day_id):
    # create a database connection
    val1 = str(day_id)
    try:
        with sqlite3.connect('../data/fast-tracker.db') as conn:
            # create a cursor
            cursor = conn.cursor()

            # Parameterized query using ? placeholder
            query_statement = """
                SELECT f.description, f.serving, f.calories, f.carbs, f.protein, f.fiber, f.fat, d.id         
                FROM foodstuffs f
                INNER JOIN meals m ON m.id IN (d.meal1, d.meal2, d.meal3, d.meal4, d.meal5)
                INNER JOIN days d
                WHERE 
                    d.id = ? AND (f.id = m.foodstuff_id);
            """
            print("calling cursor with : " + str(val1))
            cursor.execute(query_statement, (val1, ))

            rows = cursor.fetchall()
            if rows:
                #print("get_days_detail:", rows)
                # Populate Dataclass instances
                #entries = [ftdataclasses.Foodstuff(*row) for row in rows]
                entries = rows
                return entries
            else:
                print("No rows returned for day_id : " + str(day_id))

    except sqlite3.OperationalError as e:
        print("Error finding foodstuffs for day entry:", e)

def find_next_id(table_name):
    try:
        with sqlite3.connect('../data/fast-tracker.db') as conn:
            cursor = conn.cursor()

            # Query the table to find the last used ID
            #cursor.execute("SELECT * FROM ? ORDER BY id DESC LIMIT 1;", (table_name, ))
            #query = f"SELECT * FROM {table_name} WHERE id = (SELECT MAX(id) FROM {table_name})"
            query = f"SELECT MAX(id) FROM {table_name}"
            cursor.execute(query)
            max_id = cursor.fetchone()[0]

            if max_id is not None:
                next_id = max_id + 1
                print(f"Next sequential ID: {next_id}")
            else:
                next_id = 1  # Default if table is empty or has no autoincrement history
                print(f"Next sequential NOT FOUND for table {table_name}")
            return next_id
    except sqlite3.OperationalError as e:
        print("Error finding next ID sequence : " + str(e))

def get_monthly_averages(month, year):
    print("monthly IDs for : "+ str(month) + " / " + str(year))
    ids = get_month_ids(month, year)
    print("IDs for the month : " + str(month) + " : " + str(ids))
    return ids

def get_month_ids(month, year):
    with sqlite3.connect('../data/fast-tracker.db') as conn:
        cursor = conn.cursor()
        query = """
            SELECT id 
            FROM days 
            WHERE CAST(strftime('%Y', actual_date) AS INTEGER) = ? 
            AND CAST(strftime('%m', actual_date) AS INTEGER) = ?
        """
        print("get_month_ids : query : " + str(query))
        cursor.execute(query, (year, month))
        ids = cursor.fetchall()
        return ids

def get_daily_calorie_totals(month, year, ids):
    calories = []
    print("in stub get_daily_calorie_totals(month " + str(month) + ", year " + str(year) + ")")
    for id in ids:
        daily_c = get_daily_calories(id)
        calories.append(daily_c)
        #print(" : " + str(calories))
    print("complete list of days in ids array : " + str(calories))
    return calories

def get_daily_calories(day_id):
    val1 = str(day_id[0])
    day_total = 0
    with sqlite3.connect('../data/fast-tracker.db') as conn:
        cursor = conn.cursor()
        query_statement = """
            SELECT f.calories         
                FROM foodstuffs f
                INNER JOIN meals m ON m.id IN (d.meal1, d.meal2, d.meal3, d.meal4, d.meal5)
                INNER JOIN days d
                WHERE 
                    d.id = ? AND (f.id = m.foodstuff_id);
        """
        cursor.execute(query_statement, (val1, ))
        calories = cursor.fetchall()
        if len(calories) > 1:
            dt = np.array(calories)
            day_total = np.sum(dt)
        t = float(str(day_total))
        return [t, day_id[0]]

def get_daily_protein_totals(month, year, ids):
    protein = []
    print("in stub get_daily_protein_totals(month, year)")
    for id in ids:
        daily_p = get_daily_protein(id)
        protein.append(daily_p)
        #print(" : " + str(protein))
    print("complete list of days in ids array : " + str(protein))
    return protein

def get_daily_protein(day_id):
    val1 = str(day_id[0])
    day_total = 0
    print("in get_daily_protein() :" + str(day_id) + ":")
    calories = 0
    with sqlite3.connect('../data/fast-tracker.db') as conn:
        cursor = conn.cursor()
        query_statement = """
            SELECT f.protein         
                FROM foodstuffs f
                INNER JOIN meals m ON m.id IN (d.meal1, d.meal2, d.meal3, d.meal4, d.meal5)
                INNER JOIN days d
                WHERE 
                    d.id = ? AND (f.id = m.foodstuff_id);
        """
        cursor.execute(query_statement, (val1, ))
        protein = cursor.fetchall()
        if len(protein) > 1:
            dt = np.array(protein)
            day_total = np.sum(dt)
        t = float(str(day_total))
        return [t, day_id[0]]

def get_daily_fiber_totals(month, year, ids):
    fiber = []
    print("in stub get_daily_fiber_totals(month, year)")
    for id in ids:
        daily_f = get_daily_fiber(id)
        fiber.append(daily_f)
        #print(" : " + str(fiber))
    print("complete list of days in ids array : " + str(fiber))
    return fiber

def get_daily_fiber(day_id):
    val1 = str(day_id[0])
    day_total = 0
    print("in get_daily_fiber() :" + str(day_id) + ":")
    with sqlite3.connect('../data/fast-tracker.db') as conn:
        cursor = conn.cursor()
        query_statement = """
            SELECT f.fiber         
                FROM foodstuffs f
                INNER JOIN meals m ON m.id IN (d.meal1, d.meal2, d.meal3, d.meal4, d.meal5)
                INNER JOIN days d
                WHERE 
                    d.id = ? AND (f.id = m.foodstuff_id);
        """
        cursor.execute(query_statement, (val1, ))
        fiber = cursor.fetchall()
        print("debug fiber array to be totalled : " + str(fiber))
        if len(fiber) > 1:
            dt = np.array(fiber)
            day_total = np.sum(dt)
        t = float(str(day_total))
        print("debug t = " + str(t))
        return [t, day_id[0]]

def get_daily_carb_totals(month, year, ids):
    carbs = []
    print("in stub get_daily_carb_totals(month, year)")
    for id in ids:
        daily_f = get_daily_carbs(id)
        carbs.append(daily_f)
        #print(" : " + str(carbs))
    print("complete list of days in ids array : " + str(carbs))
    return carbs

def get_daily_carbs(day_id):
    val1 = str(day_id[0])
    print("in get_monthly_averages() :" + str(day_id) + ":")
    day_total = 0
    with sqlite3.connect('../data/fast-tracker.db') as conn:
        cursor = conn.cursor()
        query_statement = """
            SELECT f.carbs         
                FROM foodstuffs f
                INNER JOIN meals m ON m.id IN (d.meal1, d.meal2, d.meal3, d.meal4, d.meal5)
                INNER JOIN days d
                WHERE 
                    d.id = ? AND (f.id = m.foodstuff_id);
        """
        cursor.execute(query_statement, (val1, ))
        carbs = cursor.fetchall()
        if len(carbs) > 1:
            dt = np.array(carbs)
            day_total = np.sum(dt)
        t = float(str(day_total))
        return [t, day_id[0]]

def get_daily_fat_totals(month, year, ids):
    fat = []
    print("in stub get_daily_fat_totals(month, year)")
    for id in ids:
        daily_f = get_daily_fat(id)
        fat.append(daily_f)
        #print(" : " + str(fat))
    print("complete list of days in ids array : " + str(fat))
    return fat

def get_daily_fat(day_id):
    val1 = str(day_id[0])
    print("in get_monthly_averages() :" + str(day_id) + ":")
    day_total = 0
    with sqlite3.connect('../data/fast-tracker.db') as conn:
        cursor = conn.cursor()
        query_statement = """
            SELECT f.fat         
                FROM foodstuffs f
                INNER JOIN meals m ON m.id IN (d.meal1, d.meal2, d.meal3, d.meal4, d.meal5)
                INNER JOIN days d
                WHERE 
                    d.id = ? AND (f.id = m.foodstuff_id);
        """
        cursor.execute(query_statement, (val1, ))
        fat = cursor.fetchall()
        if len(fat) > 1:
            dt = np.array(fat)
            day_total = np.sum(dt)
        t = float(str(day_total))
        return [t, day_id[0]]

def get_month_ids_hr(month, year, user_id):
    with sqlite3.connect('../data/fast-tracker.db') as conn:
        print("month  year  user : " + str(month) + " / " + str(year) + " / " + str(user_id))
        cursor = conn.cursor()
        query = """
            SELECT id 
            FROM heartrate 
            WHERE CAST(strftime('%Y', actual_date) AS INTEGER) = ? 
            AND user_id = ?
        """
        #print("query : " + str(query))
        cursor.execute(query, (year, user_id))
        ids = [row[0] for row in cursor.fetchall()]
        return ids

def get_month_ids_bp(month, year, user_id):
    print("month  year  user : " + str(month) + " / " + str(year) + " / " + str(user_id))
    with sqlite3.connect('../data/fast-tracker.db') as conn:
        cursor = conn.cursor()
        query = """
            SELECT id 
            FROM bp 
            WHERE CAST(strftime('%Y', actual_date) AS INTEGER) = ? 
            AND user_id = ?
        """
        #print("query : " + str(query))
        cursor.execute(query, (year, user_id))
        ids = [row[0] for row in cursor.fetchall()]
        return ids

def get_daily_hr_totals(month, year, ids):
    hr = []
    print("in stub get_daily_hr_totals(month, year) :" + str(ids))
    for id in ids:
        #print("debug ID + " + str(id))
        daily_hr = get_daily_hr(id)
        hr.append(daily_hr)
        print(" : " + str(hr))
    print("complete list of days in ids array : " + str(hr))
    return hr

def get_daily_hr(hr_id):
    val1 = str(hr_id)
    print("in get_daily_hr() :" + str(hr_id) + ":")
    heartrate = 0
    with sqlite3.connect('../data/fast-tracker.db') as conn:
        cursor = conn.cursor()
        query_statement = f"""
            SELECT h.rate         
                FROM heartrate h
                WHERE h.id = {hr_id};
        """
        #print(" the query for get_daily_hr() is :" + str(query_statement))
        cursor.execute(query_statement)
        hr = [row[0] for row in cursor.fetchall()]
        return [int(hr[0]), hr_id]

def get_daily_bp_totals(month, year, ids):
    bp = []
    s_list = []
    d_list = []
    i_list = []
    print("in stub get_daily_bp_totals(month, year) :" + str(ids))
    for id in ids:
        daily_bp = get_daily_bp(id)
        s_list.append(daily_bp[0])
        d_list.append(daily_bp[1])
        i_list.append(daily_bp[2])
    bp.append(['systolic', s_list])
    bp.append(['diastolic', d_list])
    bp.append(['date', i_list])
    print("complete list of days in ids array : " + str(bp))
    return bp

def get_daily_bp(bp_id):
    val1 = str(bp_id)
    with sqlite3.connect('../data/fast-tracker.db') as conn:
        cursor = conn.cursor()
        query_statement = f"""
            SELECT *          
                FROM bp b
                WHERE b.id = {bp_id};
        """
        cursor.execute(query_statement)
        result = cursor.fetchall()
        bp = result[0]
        day_sys = int(bp[2])
        day_dia = int(bp[3])
        bp_date = int(bp[0])
        #print("return value = " + "'systolic':" + str(day_sys), "'diastolic':" + str(day_dia), "'date':" + str(bp_id))
        return [day_sys, day_dia, bp_date]

def insert_meal(meal):
    try:
        with sqlite3.connect('../data/fast-tracker.db') as conn:
            cursor = conn.cursor()

            # Insert single row
            cursor.execute(
                "INSERT INTO meals (id, foodstuff_id) VALUES (?, ?)",
                (meal.id, meal.foodstuff_id),
            )
            conn.commit()
            cursor.close()
            #conn.close()
            print(f"Inserted Meal ID: {meal.id}")
    except sqlite3.OperationalError as e:
        print("Error inserting into Meals table")

def insert_foodstuff(foodstuff):
    try:
        with sqlite3.connect('../data/fast-tracker.db') as conn:
            cursor = conn.cursor()

            # Insert single row
            cursor.execute(
                "INSERT INTO foodstuffs (id, description, serving, calories, carbs, protein, fiber, fat) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (foodstuff.id, foodstuff.description, foodstuff.serving_size, foodstuff.calories, foodstuff.carbs, foodstuff.protein, foodstuff.fiber, foodstuff.fat),
            )
            conn.commit()
            cursor.close()
            #conn.close()
            print(f"Inserted Meal ID: {foodstuff.id}")
    except sqlite3.OperationalError as e:
        print("Error inserting into Foodstuffs table")

def find_foodstuff_by_partial(search_term):
    try:
        with sqlite3.connect('../data/fast-tracker.db') as conn:
            cursor = conn.cursor()

            # Query the foodstuffs table to find matches based on partial text input
            query = f"SELECT * from foodstuffs f WHERE UPPER(f.description) LIKE UPPER('%{search_term}%')"
            cursor.execute(query)
            rows = cursor.fetchall()
            if rows:
                entries = rows
                return entries
            else:
                print("No rows returned for foodstuff description : " + str(search_term))
    except sqlite3.OperationalError as e:
        print("Error finding next ID sequence : " + str(e))