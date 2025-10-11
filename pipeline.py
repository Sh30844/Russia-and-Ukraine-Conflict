import pandas as pd
import numpy as np
import psycopg2
from dotenv import load_dotenv
import os
from datetime import datetime, timedelta
import random

# Load environment variables
load_dotenv()

# PostgreSQL credentials
PG_HOST = os.getenv("PG_HOST")
PG_DATABASE = os.getenv("PG_DATABASE")
PG_USER = os.getenv("PG_USER")
PG_PASSWORD = os.getenv("PG_PASSWORD")
PG_PORT = os.getenv("PG_PORT")

# Schema and table details
schema_name = "war"
table_name = "russia_ukraine_conflict"


# Step 1: Generate synthetic dataset

num_rows = 300

countries = ["Russia", "Ukraine"]
events = [
    "Annexation", "Artillery Bombardments", "Cross-border Raid",
    "Cyber Attack", "Drone Strike", "Encirclement",
    "Missile Launch", "Reconnaissance Operation", "Special Forces Operation",
    "Supply Line Interruption", "Territorial Defense"
]
oblasts = [
    "Chernihivska", "Chernivetska", "Dnipropetrovska", "Donetska",
    "Kharkivska", "Khersonska", "Kirovohradska", "Krymea",
    "Kyivska", "Luhanska", "Lvivska", "Mykolaivska",
    "Odeska", "Poltavska", "Rivnenska", "Sumska",
    "Vinnytska", "Zaporizka", "Zhytomyrska"
]

data = []
start_date = datetime(2022, 2, 24)  # Start of conflict

for _ in range(num_rows):
    date = start_date + timedelta(days=random.randint(0, 1000))
    casualties = random.randint(0, 5000)
    injured = random.randint(0, 7000)
    captured = random.randint(0, 2000)
    civilian_casualties = random.randint(0, 3000)
    new_recruits = random.randint(0, 1000)
    combat_intensity = round(random.uniform(0, 10), 1)
    territory_status = random.choice(["occupied", "not_occupied"])
    percentage_occupied = round(random.uniform(0, 100), 1)
    area_occupied = round(random.uniform(0, 10000), 1)
    
    data.append([
        date,
        random.choice(countries),
        random.choice(events),
        random.choice(oblasts),
        casualties,
        injured,
        captured,
        civilian_casualties,
        new_recruits,
        combat_intensity,
        territory_status,
        percentage_occupied,
        area_occupied
    ])

df = pd.DataFrame(data, columns=[
    "Enter_a_date", "Country", "Event", "Oblast",
    "Casualties", "Injured", "Captured", "Civilian_Casualties",
    "New_Recruits", "Combat_Intensity", "Territory_Status",
    "Percentage_Occupied", "Area_Occupied"
])

# Compute total soldier casualties
df["Total_Soldier_Casualties"] = df[["Casualties", "Injured", "Captured"]].sum(axis=1)


# Step 2: Upload to PostgreSQL

print("Uploading data to PostgreSQL...")

conn = psycopg2.connect(
    host=PG_HOST,
    database=PG_DATABASE,
    user=PG_USER,
    password=PG_PASSWORD,
    port=PG_PORT
)
cur = conn.cursor()

# Create schema if not exists
cur.execute(f"CREATE SCHEMA IF NOT EXISTS {schema_name};")

# Drop & recreate table
cur.execute(f"DROP TABLE IF EXISTS {schema_name}.{table_name};")
cur.execute(f"""
CREATE TABLE {schema_name}.{table_name} (
    id SERIAL PRIMARY KEY,
    enter_a_date DATE,
    country TEXT,
    event TEXT,
    oblast TEXT,
    casualties BIGINT,
    injured BIGINT,
    captured BIGINT,
    civilian_casualties BIGINT,
    new_recruits BIGINT,
    combat_intensity FLOAT,
    territory_status TEXT,
    percentage_occupied FLOAT,
    area_occupied FLOAT,
    Total_Soldier_Casualties BIGINT
);
""")

insert_query = f"""
INSERT INTO {schema_name}.{table_name} (
    enter_a_date, country, event, oblast, casualties, injured,
    captured, civilian_casualties, new_recruits, combat_intensity,
    territory_status, percentage_occupied, area_occupied, Total_Soldier_Casualties
) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

for _, row in df.iterrows():
    cur.execute(insert_query, (
        row["Enter_a_date"],
        row["Country"],
        row["Event"],
        row["Oblast"],
        row["Casualties"],
        row["Injured"],
        row["Captured"],
        row["Civilian_Casualties"],
        row["New_Recruits"],
        row["Combat_Intensity"],
        row["Territory_Status"],
        row["Percentage_Occupied"],
        row["Area_Occupied"],
        row["Total_Soldier_Casualties"]
    ))

conn.commit()
cur.close()
conn.close()

print("✅ Synthetic data successfully uploaded to PostgreSQL!")
