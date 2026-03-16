import sqlite3
import random
import math

def get_connection():
    return sqlite3.connect("racing.db")

def get_pp_options():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT PP FROM type_car ORDER BY PP")
    options = [row[0] for row in cursor.fetchall()]
    conn.close()
    return options

def try_randomize(min_time, max_time, allowed_pp, no_rain, force_rain, sophy_only):
    conn = get_connection()
    cursor = conn.cursor()

    # 1 - Random Track
    cursor.execute("SELECT ID_Track, TRACK, TRACK_REGION FROM track_list ORDER BY RANDOM() LIMIT 1")
    track = cursor.fetchone()
    track_id, track_name, track_region = track

    # 2 - Random Layout with optional filters
    layout_query = 'SELECT ID_LAYOUT, Layout, RAIN, "Length (KM)" FROM layout_track WHERE ID_TRACK = ?'
    layout_params = [track_id]

    if force_rain:
        layout_query += ' AND RAIN = "Y"'
    if sophy_only:
        layout_query += ' AND SOPHY_AVAILABLE = "Y"'

    layout_query += " ORDER BY RANDOM() LIMIT 1"
    cursor.execute(layout_query, layout_params)
    layout = cursor.fetchone()

    if layout is None:
        conn.close()
        return None

    layout_id, layout_name, layout_rain, layout_length_km = layout

    if isinstance(layout_length_km, str):
        layout_length_km = float(layout_length_km.replace(",", "."))

    # 3 - Rain Selection
    if no_rain or str(layout_rain).strip() == "N":
        cursor.execute("SELECT RAIN_TYPE FROM rain_type WHERE ID_RAIN = 1")
    elif force_rain:
        cursor.execute("SELECT RAIN_TYPE FROM rain_type WHERE ID_RAIN != 1 ORDER BY RANDOM() LIMIT 1")
    else:
        cursor.execute("SELECT RAIN_TYPE FROM rain_type ORDER BY RANDOM() LIMIT 1")
    rain = cursor.fetchone()[0]

    # 4 - Time of Day valid for that Track
    cursor.execute("SELECT Part_Day FROM part_day WHERE ID_Track = ? ORDER BY RANDOM() LIMIT 1", (track_id,))
    time_of_day = cursor.fetchone()[0]

    # 5 - Random Car Class
    if allowed_pp:
        placeholders = ",".join("?" * len(allowed_pp))
        cursor.execute(f'SELECT Region, PP, "Average Speed (KM_Hour)" FROM type_car WHERE PP IN ({placeholders}) ORDER BY RANDOM() LIMIT 1', allowed_pp)
    else:
        cursor.execute('SELECT Region, PP, "Average Speed (KM_Hour)" FROM type_car ORDER BY RANDOM() LIMIT 1')
    car = cursor.fetchone()
    if car is None:
        conn.close()
        return None
    car_region, car_pp, car_speed = car

    # 6 - Calculate Lap Time
    lap_time_minutes = (layout_length_km / car_speed) * 60

    # 7 - Build ALL valid race options
    cursor.execute("SELECT ID_TYPE_RACE, [Type Race] FROM type_race")
    race_types = cursor.fetchall()

    valid_options = []
    for rt_id, rt_name in race_types:
        rt_name = rt_name.strip()
        cursor.execute("SELECT VALUE FROM lenght_race WHERE ID_TYPE_RACE = ?", (rt_id,))
        lengths = [row[0] for row in cursor.fetchall()]

        for length in lengths:
            if rt_name == "Endurance":
                total_time = length
            else:
                total_time = length * lap_time_minutes

            if min_time is not None and total_time < min_time:
                continue
            if max_time is not None and total_time > max_time:
                continue

            valid_options.append((rt_id, rt_name, length, total_time))

    if not valid_options:
        conn.close()
        return None

    # 8 - Pick randomly from valid options
    chosen = random.choice(valid_options)
    race_type_id, race_type_name, race_length, total_time = chosen

    if race_type_name == "Endurance":
        avg_laps = math.ceil(race_length / lap_time_minutes)
    else:
        avg_laps = race_length

    conn.close()

    return {
        "track": track_name,
        "track_region": track_region,
        "layout": layout_name,
        "weather": rain,
        "time_of_day": time_of_day,
        "car_region": car_region,
        "car_pp": car_pp,
        "race_type": race_type_name,
        "race_length": race_length,
        "lap_time_min": round(lap_time_minutes, 2),
        "avg_laps": avg_laps,
        "total_time": round(total_time, 1),
    }

def randomize_race(min_time=None, max_time=None, allowed_pp=None, no_rain=False, force_rain=False, sophy_only=False):
    MAX_ATTEMPTS = 20

    for attempt in range(MAX_ATTEMPTS):
        result = try_randomize(min_time, max_time, allowed_pp, no_rain, force_rain, sophy_only)
        if result is not None:
            return result

    return None