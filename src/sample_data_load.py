import sqlite3
# This class will populate the database table with real or sample data
# The shell will be in the project, then in actual usage, it will be added to gitignore
#

import sqlite3

def create_test_data():

    # create a database connection
    try:
        with sqlite3.connect('../data/fast-tracker.db') as conn:
            # create a cursor
            cursor = conn.cursor()

            days_data = [
                (1, 'Tuesday', 1, '2026-12-01', 1, 0, 0, 0, 0),
            ]
            meals_data = [
                (1, 1),
            ]
            foodstuffs_data = [
                (1, 'Wheat Bagel', 1, 220, 45, 10, 6, 2),
            ]
            bp_data = [
                (1, '2026-12-01', 116, 79, 1),
            ]
            hr_data = [
                (1, '2026-12-01', 60, 1 ),
            ]

            cursor.executemany("INSERT INTO days (id, name, user_id, actual_date, meal1, meal2, meal3, meal4, meal5) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", days_data)
            cursor.executemany("INSERT INTO meals (id, foodstuff_id) VALUES (?, ?)", meals_data)
            cursor.executemany("INSERT INTO foodstuffs (id, description, serving, calories, carbs, protein, fiber, fat) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", foodstuffs_data)
            cursor.executemany("INSERT INTO bp (id, actual_date, systolic, diastolic,  user_id) VALUES (?, ?, ?, ?, ?)", bp_data)
            cursor.executemany("INSERT INTO heartrate (id, actual_date, rate, user_id) VALUES (?, ?, ?, ?)", hr_data)

            # commit the changes
            conn.commit()

            print("DAYS, MEALS, FOODSTUFFS, BP, HEARTRATE tables updated successfully.")
    except sqlite3.OperationalError as e:
        print("Failed to create/update days, meals, foodstuffs, bp, and heartrate table:", e)