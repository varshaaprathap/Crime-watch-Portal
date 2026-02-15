import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os

load_dotenv()
DB_URL = os.getenv("DB_URL")
CSV_FILE = "C:\\Users\\prath\\Downloads\\test project\\crime_data_with_station_code.csv"

def clean_dates(col):
    # Tries multiple formats to parse dates
    formats = ['%d-%m-%Y %H:%M', '%m/%d/%Y %H:%M', '%Y-%m-%d %H:%M:%S']
    parsed = pd.Series([pd.NaT]*len(col), index=col.index)
    for fmt in formats:
        mask = parsed.isna()
        if not mask.any(): break
        parsed[mask] = pd.to_datetime(col[mask], format=fmt, errors='coerce')
    return parsed

def main():
    print("Connecting to DB...")
    engine = create_engine(DB_URL)
    
    print(f"Reading {CSV_FILE}...")
    df = pd.read_csv(CSV_FILE)
    
    # Rename columns to match DB table (lowercase, no spaces)
    df = df.rename(columns={
        'Report Number': 'report_number', 'Date Reported': 'date_reported',
        'Date of Occurrence': 'date_of_occurrence', 'Time of Occurrence': 'time_of_occurrence',
        'City': 'city', 'Crime Code': 'crime_code', 'Crime Description': 'crime_description',
        'Victim Age': 'victim_age', 'Victim Gender': 'victim_gender', 'Weapon Used': 'weapon_used',
        'Crime Domain': 'crime_domain', 'Police Deployed': 'police_deployed',
        'Case Closed': 'case_closed', 'Date Case Closed': 'date_case_closed',
        'Area': 'area', 'Pincode': 'pincode', 'Latitude': 'latitude', 
        'Longitude': 'longitude', 'Station_Code': 'station_code'
    })
    
    # Clean Dates
    df['date_reported'] = clean_dates(df['date_reported'])
    df['date_of_occurrence'] = clean_dates(df['date_of_occurrence'])
    df['time_of_occurrence'] = clean_dates(df['time_of_occurrence'])
    
    # Only keep columns that exist in our SQL table
    valid_cols = ['report_number', 'date_reported', 'date_of_occurrence', 'time_of_occurrence', 
                  'city', 'crime_code', 'crime_description', 'victim_age', 'victim_gender', 
                  'weapon_used', 'crime_domain', 'police_deployed', 'case_closed', 
                  'date_case_closed', 'area', 'pincode', 'latitude', 'longitude', 'station_code']
    
    df = df[valid_cols]
    
    print("Uploading to PostgreSQL...")
    df.to_sql('crimes', engine, if_exists='replace', index=False)
    print("Success! Data loaded.")

if __name__ == "__main__":
    main()