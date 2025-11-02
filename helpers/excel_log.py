import os
import pandas as pd
from datetime import datetime, timedelta
from config import EXCEL_FILE

def load_message_log():
    if not os.path.exists(EXCEL_FILE):
        df = pd.DataFrame(columns=["Name", "Company", "Last_Message_Time"])
        df.to_excel(EXCEL_FILE, index=False)
        return df
    return pd.read_excel(EXCEL_FILE)

def save_message_log(df):
    df.to_excel(EXCEL_FILE, index=False)

def was_recently_messaged(df, name, company):
    row = df[(df["Name"] == name) & (df["Company"] == company)]
    if row.empty:
        return False
    last_time = pd.to_datetime(row["Last_Message_Time"].values[0])
    return (datetime.now() - last_time) < timedelta(hours=24)

def update_message_log(df, name, company):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    existing = (df["Name"] == name) & (df["Company"] == company)
    if df[existing].empty:
        df.loc[len(df)] = [name, company, now]
    else:
        df.loc[existing, "Last_Message_Time"] = now
    save_message_log(df)
