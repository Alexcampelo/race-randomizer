import pandas as pd
import sqlite3
import os

def import_excel_to_sqlite():
    excel_file = "Gt7_Randomizer.xlsx"
    db_file = "racing.db"
    if not os.path.exists(excel_file):
        print(f"Error: {excel_file} not found!")
        return

    conn = sqlite3.connect(db_file)

    sheets = {
        "TRACK_LIST"   : "track_list",
        "LAYOUT_TRACK" : "layout_track",
        "TYPE_CAR"     : "type_car",
        "RAIN_TYPE"    : "rain_type",
        "PART_DAY"     : "part_day",
        "TYPE_RACE"    : "type_race",
        "LENGHT_RACE"  : "lenght_race"
    }
    for sheet_name, table_name in sheets.items():
        df = pd.read_excel(excel_file, sheet_name=sheet_name)
        df.to_sql(table_name, conn, if_exists="replace", index=False)
        print(f"✅ {sheet_name} imported! ({len(df)} rows)")
    
    conn.close()
    print("\n🏁 Database created successfully!")

if __name__ == "__main__":
    import_excel_to_sqlite()