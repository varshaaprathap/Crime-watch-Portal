import pandas as pd
from sqlalchemy import create_engine, text
import folium
from folium.plugins import HeatMap
import pdfplumber
import re
from datetime import datetime, timedelta
import streamlit as st
import altair as alt
from dotenv import load_dotenv
import os
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import io
import bcrypt
from scipy.spatial.distance import cdist
from scipy.cluster.vq import kmeans2
from sklearn.cluster import DBSCAN
from scipy import stats
import numpy as np
from typing import List, Dict, Tuple
import json
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import joblib 
from folium.plugins import HeatMap
import random

# Load environment variables (DB credentials)
load_dotenv()
DB_URL = os.getenv("DB_URL")


def connect_db():
    return create_engine(DB_URL)


# ==========================================
# 1. ADVANCED PREDICTION MODULE 
# ==========================================


class CrimePredictor:
    # Main functionality: Generates crime predictions using Random Forest and Spatial Clustering"""
    """
    WHAT: The core Machine Learning engine of the project.
    HOW: Uses Random Forest for classification and DBSCAN for spatial analysis.
    WHY: This transforms the project from a simple 'map' into a 'predictive' system.
    """
    
    def __init__(self):
        # Initialize the ML model and encoders
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.le_area = LabelEncoder()
        self.model_path = "crime_rf_model.pkl"
        self.is_trained = False

    def _prepare_ml_features(self, df):
        """Internal helper to convert raw data into numbers for the AI"""
        """
        WHAT: Prepares raw data for the AI by extracting features.
        HOW: Extracts Hour, Day, and Month from timestamps and encodes text to numbers.
        WHY: Machine Learning models cannot 'read' text; they require numerical features.
        """
        df = df.copy()
        # Convert dates to numbers the model can understand
        df['hour'] = df['date_of_occurrence'].dt.hour
        df['day_of_week'] = df['date_of_occurrence'].dt.dayofweek
        df['month'] = df['date_of_occurrence'].dt.month
        
        # Label Encode the Area names
        df['area_enc'] = self.le_area.fit_transform(df['area'].astype(str))
        
        # Define features: Time, Day, Month, Location, and Area ID
        features = ['hour', 'day_of_week', 'month', 'latitude', 'longitude', 'area_enc']
        
        # Map Risk_Level text to numbers (Target)
        risk_map = {'Normal': 0, 'Medium': 1, 'High': 2}
        target = df['risk_level'].map(risk_map).fillna(0)
        
        return df[features], target

    def train_model(self, df):
        """Train the model on your 2000 records"""
        """
        WHAT: Trains the Random Forest model.
        HOW: Learns the relationship between Time/Location and the Risk Level.
        WHY: Allows the system to identify complex patterns in Chennai's crime history.
        """
        try:
            X, y = self._prepare_ml_features(df)
            self.model.fit(X, y)
            # Save the trained model and encoder for later use
            joblib.dump((self.model, self.le_area), self.model_path)
            self.is_trained = True
            return True
        except Exception as e:
            print(f"Training Error: {e}")
            return False

    def predict_future_hotspots(self, df: pd.DataFrame, days_ahead: int = 7) -> List[Dict]:
        """Predict hotspots using a combination of DBSCAN and Random Forest"""
        """
        WHAT: Generates a forecast for the coming week.
        HOW: Finds current clusters via DBSCAN, then asks Random Forest to predict their risk for a future date.
        WHY: Gives commanders a 'heads up' on where crime is likely to spike.
        """
        # 1. First, find WHERE the hotspots are using your existing DBSCAN logic
        spatial_clusters = self._analyze_spatial_patterns(df)
        predictions = []
        target_date = datetime.now() + timedelta(days=days_ahead)

        # Try to load the trained model
        try:
            self.model, self.le_area = joblib.load(self.model_path)
        except:
            if not self.is_trained: self.train_model(df)

        for cluster in spatial_clusters:
            # 2. Use Random Forest to predict the RISK of this specific cluster
            area_name = cluster['primary_area']
            
            # Prepare input for prediction (Predicting for 8 PM on the target date)
            try:
                area_enc = self.le_area.transform([area_name])[0]
            except:
                area_enc = 0 # Fallback for new areas

            feature_names = ['hour', 'day_of_week', 'month', 'latitude', 'longitude', 'area_enc']
            input_df = pd.DataFrame([[20, target_date.weekday(), target_date.month, 
                          cluster['center_lat'], cluster['center_lon'], area_enc]], 
                        columns=feature_names)
            risk_idx = self.model.predict(input_df)[0]
            confidence = self.model.predict_proba(input_df).max()
            
            risk_labels = {0: 'Normal', 1: 'Medium', 2: 'High'}
            
            # Only add to predictions if the AI thinks it's Medium or High Risk
            if risk_idx >= 1: 
                prediction = {
                    'prediction_type': 'hotspot',
                    'prediction_date': datetime.now().date(),
                    'target_date': target_date.date(),
                    'location_latitude': cluster['center_lat'],
                    'location_longitude': cluster['center_lon'],
                    'area': area_name,
                    'station_code': cluster['primary_station'],
                    'predicted_risk': risk_labels[risk_idx],
                    'confidence_score': round(confidence, 2),
                    'metadata': {
                        'model_type': 'Random Forest Classifier',
                        'features_used': ['Time', 'Day', 'Location', 'Area History']
                    }
                }
                predictions.append(prediction)
        
        return predictions

    def _analyze_spatial_patterns(self, df: pd.DataFrame) -> List[Dict]:
        """Keep your existing DBSCAN logic to find the clusters"""
        """
        WHAT: Uses DBSCAN to find geographical clusters of crime.
        HOW: Identifies regions where at least 3 crimes occurred close to each other (eps=0.005).
        WHY: Essential for noise-reduction; it ignores isolated, random incidents to focus on hotspots.
        """
        if len(df) < 5: return []
        coords = df[['latitude', 'longitude']].values
        dbscan = DBSCAN(eps=0.005, min_samples=3)
        clusters = dbscan.fit_predict(coords)
        
        df = df.copy()
        df['cluster'] = clusters
        cluster_info = []
        
        for cluster_id in df['cluster'].unique():
            if cluster_id == -1: continue
            cluster_data = df[df['cluster'] == cluster_id]
            
            p_area = cluster_data['area'].mode()[0] if not cluster_data['area'].mode().empty else 'Unknown'
            p_station = cluster_data['station_code'].mode()[0] if 'station_code' in cluster_data.columns and not cluster_data['station_code'].mode().empty else None

            cluster_info.append({
                'center_lat': cluster_data['latitude'].mean(),
                'center_lon': cluster_data['longitude'].mean(),
                'primary_area': p_area,
                'primary_station': p_station,
                'crimes': cluster_data
            })
        return cluster_info

# ==========================================
# 2. SECURITY & USER MANAGEMENT
# ==========================================


def validate_password_strength(password):
    """
    WHAT: Checks if a password meets safety standards.
    WHY: Standard security practice to prevent weak accounts in a police system.
    """
    if len(password) < 9: return False, "Password must be at least 9 characters long."
    if not re.search(r"[A-Z]", password): return False, "Password must contain at least one Uppercase letter."
    if not re.search(r"\d", password): return False, "Password must contain at least one number."
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password): return False, "Password must contain at least one special character."
    return True, "Valid"


def validate_username_format(username, role):
    expected_prefix = f"{role}_"
    if not username.startswith(expected_prefix): return False, f"Username must start with '{expected_prefix}'"
    if len(username) <= len(expected_prefix): return False, "Invalid format! Add a name after the prefix."
    return True, "Valid"


def user_exists(username):
    engine = connect_db()
    try:
        with engine.connect() as conn:
            if conn.execute(text("SELECT 1 FROM users WHERE username = :u"), {"u": username}).fetchone(): return True
    except: return False
    return False


def create_new_user(username, password, full_name, role):
    """
    WHAT: Registers a new user with a hashed password.
    HOW: Uses Bcrypt to scramble the password before saving it to the DB.
    WHY: Protects user credentials even if the database is leaked.
    """
    if user_exists(username): return False, "User already exists!"
    valid_u, msg_u = validate_username_format(username, role)
    if not valid_u: return False, msg_u
    valid_p, msg_p = validate_password_strength(password)
    if not valid_p: return False, msg_p

    engine = connect_db()
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    try:
        with engine.begin() as conn:
            conn.execute(text("INSERT INTO users (username, password_hash, full_name, role) VALUES (:u, :p, :f, :r)"),
                         {"u": username, "p": hashed, "f": full_name, "r": role})
        
        # --- LOG ADDED HERE ---
        log_event(st.session_state.get('username', 'System'), "Admin", "USER_MANAGEMENT", f"Created new user: {username}")
        
        return True, "User created successfully."
    except Exception as e: return False, f"Error: {e}"


def update_user_password(username, new_password):
    valid, msg = validate_password_strength(new_password)
    if not valid: return False, msg
    engine = connect_db()
    hashed = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    try:
        with engine.begin() as conn:
            conn.execute(text("UPDATE users SET password_hash = :p WHERE username = :u"), {"p": hashed, "u": username})
        return True, "Password updated."
    except Exception as e: return False, f"Error: {e}"


def delete_user(username):
    engine = connect_db()
    try:
        with engine.begin() as conn:
            conn.execute(text("DELETE FROM users WHERE username = :u"), {"u": username})
        return True, "User deleted."
    except Exception as e: return False, f"Error: {e}"


def log_event(username, role, action, details):
    """Creates an immutable entry in the system logs."""
    """
    WHAT: An immutable audit trail system.
    HOW: Appends a record of every important action to the 'system_logs' table.
    WHY: Accountability. In policing, we must know who did what and when.
    """
    engine = connect_db()
    try:
        with engine.begin() as conn:
            conn.execute(
                text("""
                    INSERT INTO system_logs (username, user_role, action_type, details) 
                    VALUES (:u, :r, :a, :d)
                """),
                # We add '127.0.0.1' as a default IP for testing
                {"u": username, "r": role, "a": action, "d": details}
            )
    except Exception as e:
        # Check your terminal if you see this error!
        print(f"Logging Error: {e}")
# ==========================================
# 3. DATA PROCESSING
# ==========================================


@st.cache_data
def get_pincode_lookup():
    engine = connect_db()
    try:
        query = "SELECT pincode, AVG(latitude) as lat, AVG(longitude) as lon FROM crimes WHERE longitude > 79 GROUP BY pincode"
        df = pd.read_sql(query, engine)
        return {row['pincode']: (row['lat'], row['lon']) for _, row in df.iterrows()}
    except: return {}


def generate_fir_template_pdf():
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, 750, "OFFICIAL CRIME REPORT (FIR) TEMPLATE")
    fields = [
        "Report Number:", "Date Reported (YYYY-MM-DD HH:MM):", "Date of Occurrence (YYYY-MM-DD HH:MM):",
        "Time of Occurrence (HH:MM):", "City:", "Crime Code:", "Crime Description:", "Victim Age:",
        "Victim Gender (M/F/O):", "Weapon Used:", "Crime Domain:", "Police Deployed (Count):",
        "Case Closed (Yes/No):", "Date Case Closed (YYYY-MM-DD):", "Area:", "Pincode:", "Station Code:"
    ]
    y = 700
    c.setFont("Helvetica-Bold", 12)
    for field in fields:
        c.drawString(50, y, field)
        c.line(300, y, 550, y)
        y -= 35
    c.save()
    buffer.seek(0)
    return buffer


def extract_data_from_pdf(pdf_file):
    """
    WHAT: Automated FIR Parser.
    HOW: Uses Regex to find labels like 'Pincode:' or 'Area:' inside a PDF document.
    WHY: Allows officers to simply upload a report rather than typing data manually.
    """
    data = {}
    try:
        with pdfplumber.open(pdf_file) as pdf:
            # --- FIX: Combine text from ALL pages ---
            full_text = ""
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    full_text += page_text + "\n"
           
            # Use the combined 'full_text' for regex searches
            def get_val(label):
                match = re.search(rf"{re.escape(label)}\s*(.*)", full_text, re.IGNORECASE)
                return match.group(1).strip() if match else None


            data['pincode'] = get_val("Pincode:")
            data['crime_description'] = get_val("Crime Description:")
            data['city'] = get_val("City:")
            data['area'] = get_val("Area:")
            data['station_code'] = get_val("Station Code:")
            data['victim_gender'] = get_val("Victim Gender (M/F/O):")
            data['case_closed'] = get_val("Case Closed (Yes/No):")
            data['weapon_used'] = get_val("Weapon Used:")
            data['crime_domain'] = get_val("Crime Domain:")
           
            try: data['victim_age'] = int(get_val("Victim Age:"))
            except: data['victim_age'] = None
            try: data['police_deployed'] = int(get_val("Police Deployed (Count):"))
            except: data['police_deployed'] = None
            try: data['crime_code'] = int(get_val("Crime Code:"))
            except: data['crime_code'] = 0


            now = pd.Timestamp.now()
            occur_date = get_val("Date of Occurrence (YYYY-MM-DD HH:MM):")
            data['date_of_occurrence'] = pd.to_datetime(occur_date, errors='coerce') if occur_date else now
           
            occur_time = get_val("Time of Occurrence (HH:MM):")
            data['time_of_occurrence'] = pd.to_datetime(occur_time, format='%H:%M', errors='coerce') if occur_time else pd.NaT


            rep_date = get_val("Date Reported (YYYY-MM-DD HH:MM):")
            data['date_reported'] = pd.to_datetime(rep_date, errors='coerce') if rep_date else now


            r_num = get_val("Report Number:")
            data['report_number'] = int(r_num) if r_num and r_num.isdigit() else int(datetime.now().timestamp())


    except Exception as e:
        st.error(f"PDF Error: {e}")
        return None
    return data


# def process_bulk_csv(csv_file):
#     """
#     WHAT: Handles large historical datasets.
#     HOW: Reads CSV, cleans column names, lookups GPS coordinates, and saves to DB.
#     WHY: Necessary for 'Batch' processing when years of crime data are being imported.
#     """
#     engine = connect_db()
#     try:
#         df = pd.read_csv(csv_file)
#         df.columns = [c.lower().replace(' ', '_') for c in df.columns]
#         for col in ['date_reported', 'date_of_occurrence', 'time_of_occurrence']:
#             if col in df.columns: df[col] = pd.to_datetime(df[col], errors='coerce')
       
#         lookup = get_pincode_lookup()
#         df['latitude'] = df['pincode'].apply(lambda x: lookup.get(str(x), (None, None))[0])
#         df['longitude'] = df['pincode'].apply(lambda x: lookup.get(str(x), (None, None))[1])
#         df = df.dropna(subset=['latitude'])
       
#         with engine.begin() as conn:
#             df.to_sql('crimes', conn, if_exists='append', index=False)
#         log_event(
#             st.session_state.get('username', 'Admin'), 
#             st.session_state.get('role', 'Admin'), 
#             "BULK_DATA_UPLOAD", 
#             f"Processed CSV upload: {len(df)} records added."
#         )
#         run_full_analysis()
#         return True, f"Added {len(df)} records."
#     except Exception as e: return False, f"Error: {e}"
def process_bulk_csv(csv_file):
    engine = connect_db()
    try:
        df = pd.read_csv(csv_file)
        df.columns = [c.lower().replace(' ', '_') for c in df.columns]
        
        # 1. Column Mapping
        mapping = {
            'date_occurrence': 'date_of_occurrence',
            'time_occurrence': 'time_of_occurrence'
        }
        df = df.rename(columns=mapping)

        # 2. FORCE DATA TYPES (This fixes your current error)
        # Ensure report_number and crime_code are treated as text, not numbers
        if 'report_number' in df.columns:
            df['report_number'] = df['report_number'].astype(str)
        if 'crime_code' in df.columns:
            df['crime_code'] = df['crime_code'].astype(str)
        
        # 3. Handle Dates
        for col in ['date_reported', 'date_of_occurrence', 'time_of_occurrence']:
            if col in df.columns: 
                df[col] = pd.to_datetime(df[col], errors='coerce')
        
        # 4. GPS Lookup
        lookup = get_pincode_lookup()
        df['latitude'] = df['pincode'].apply(lambda x: lookup.get(str(x), (None, None))[0])
        df['longitude'] = df['pincode'].apply(lambda x: lookup.get(str(x), (None, None))[1])
        df = df.dropna(subset=['latitude', 'longitude'])
        
        # 5. Save to DB
        with engine.begin() as conn:
            df.to_sql('crimes', conn, if_exists='append', index=False)
            
        log_event(st.session_state.get('username', 'Admin'), "Admin", "BULK_UPLOAD", "Success")
        run_full_analysis()
        return True, f"Successfully added {len(df)} records."
        
    except Exception as e: 
        return False, f"Upload Error: {e}"
# ==========================================
# 4. ANALYSIS & PREDICTION (INTEGRATED)
# ==========================================


def run_full_analysis(new_data=None):
    """
    WHAT: The 'Brain' refresh function.
    HOW: 1. Saves new FIRs. 2. Recalculates Risk Levels for all areas. 3. Retrains the AI model.
    WHY: Ensures that every time a new crime is reported, the AI immediately learns from it.
    """
    engine = connect_db()
    
    # 1. If new FIR data is passed, save it to the database
    if new_data:
        # Convert dict to DataFrame
        new_df = pd.DataFrame([new_data])
        # Ensure dates are proper objects
        for col in ['date_reported', 'date_of_occurrence', 'time_of_occurrence']:
            if col in new_df.columns:
                new_df[col] = pd.to_datetime(new_df[col], errors='coerce')
                
        with engine.begin() as conn:
            new_df.to_sql('crimes', conn, if_exists='append', index=False)
            st.success("New FIR record saved to database.")

        report_no = new_data.get('report_number', 'Unknown')
        log_event(
            st.session_state.get('username', 'System'), 
            st.session_state.get('role', 'Officer'), 
            "FIR_UPLOAD", 
            f"New FIR record saved. Report No: {report_no}"
        )
    # 2. Refresh the statistical risk levels (The Labels)
    df = pd.read_sql("SELECT * FROM crimes WHERE longitude > 79", engine)
    if df.empty: return

    summary = df.groupby('pincode').agg(
        crime_count=('report_number', 'size'),
        latitude=('latitude', 'mean'),
        longitude=('longitude', 'mean'),
        area=('area', 'first')
    ).reset_index()

    # Create the 'Answer Key' (Labels) for the ML model
    summary['risk_level'] = pd.qcut(summary['crime_count'], 3, labels=['Normal', 'Medium', 'High'], duplicates='drop')
    summary['calculation_date'] = pd.Timestamp.now()

    with engine.begin() as conn:
        summary.to_sql('risk_level_history', conn, if_exists='append', index=False)

    # 3. TRIGGER ML RETRAINING
    # This is the secret sauce: The model now learns from the 2000 + the new record
    predictor = CrimePredictor()
    
    # Merge crime data with the new risk labels we just calculated
    training_df = df.merge(summary[['pincode', 'risk_level']], on='pincode', how='left').fillna('Normal')
    training_df['date_of_occurrence'] = pd.to_datetime(training_df['date_of_occurrence'])
    
    success = predictor.train_model(training_df)
    if success:
        st.info("AI Model successfully retrained with updated FIR data.")

def predict_future_risk():
    """
    Connects to DB, prepares the 2000 records, trains the RF model, 
    and returns next-day/next-week forecasts.
    """
    engine = connect_db()
    
    # 1. Load your dataset
    # We join 'crimes' with 'risk_level_history' to give the model 'answers' (labels) to learn from
    query = """
        SELECT c.*, h.risk_level 
        FROM crimes c
        LEFT JOIN (
            SELECT DISTINCT ON (pincode) pincode, risk_level 
            FROM risk_level_history 
            ORDER BY pincode, calculation_date DESC
        ) h ON c.pincode = h.pincode
        WHERE c.longitude > 79
    """
    df = pd.read_sql(query, engine)
    
    if df.empty:
        return pd.DataFrame(), pd.DataFrame()

    # Ensure dates are in datetime format for feature extraction
    df['date_of_occurrence'] = pd.to_datetime(df['date_of_occurrence'])
    
    # 2. Initialize and Train the Random Forest
    predictor = CrimePredictor()
    # This uses your 2000 records to "fit" the model
    with st.spinner("Training Random Forest Model..."):
        predictor.train_model(df)
    
    # 3. Generate Predictions for Next Week (Hotspots)
    # This now uses the trained model inside the class
    hotspot_preds = predictor.predict_future_hotspots(df, days_ahead=7)
    
    if hotspot_preds:
        next_week_df = pd.DataFrame(hotspot_preds)
        # Clean up for UI display
        next_week_df = next_week_df.rename(columns={
            'confidence_score': 'probability',
            'station_code': 'pincode',
            'predicted_risk': 'risk_level'
        })
        next_week_df['probability'] = next_week_df['probability'] * 100
        
        # 4. Filter for 'Next Day' (Highest Probability High-Risk zones)
        next_day_df = next_week_df[next_week_df['risk_level'] == 'High'].head(3).copy()
        
        # Format columns for the Streamlit tables
        display_cols = ['area', 'pincode', 'risk_level', 'probability']
        return next_day_df[display_cols], next_week_df[display_cols]
    
    return pd.DataFrame(), pd.DataFrame()

def get_feature_importance():
    """Extracts feature importance from the trained Random Forest model"""
    """
    WHAT: Explainable AI (XAI).
    HOW: Queries the Random Forest model to see which features (Hour, Day, etc.) influenced its decisions.
    WHY: To build trust with police. It proves the AI is looking at logic, not just random guessing.
    """
    try:
        # Load the saved model and the area encoder
        # We only need the model (first item in the tuple) for importance scores
        model, _ = joblib.load("crime_rf_model.pkl")
        
        # These are the 6 features defined in our _prepare_ml_features function
        features = ['Hour', 'Day of Week', 'Month', 'Latitude', 'Longitude', 'Area ID']
        importances = model.feature_importances_
        
        # Create a clean DataFrame for the Streamlit chart
        importance_df = pd.DataFrame({
            'Feature': features,
            'Importance': importances
        }).sort_values(by='Importance', ascending=False)
        
        return importance_df
    except Exception as e:
        # If the model file doesn't exist yet, return an empty DataFrame
        print(f"Feature Importance Error: {e}")
        return pd.DataFrame()
    
def get_latest_map_data():
    """
    Fetches the most recent risk levels for each area to display on the map.
    """
    engine = connect_db()
    try:
        # Gets the latest calculated risk level for every unique pincode
        query = """
            SELECT DISTINCT ON (pincode) * FROM risk_level_history 
            ORDER BY pincode, calculation_date DESC
        """
        df = pd.read_sql(query, engine)
        
        # If the history table is empty, run analysis once to generate it
        if df.empty:
            run_full_analysis()
            df = pd.read_sql(query, engine)
            
        return df
    except Exception as e:
        print(f"Error fetching map data: {e}")
        return pd.DataFrame()
def generate_map(df):
    """Creates the Folium Map with Heatmap and Risk Circles"""
    if df.empty: 
        return folium.Map(location=[13.0827, 80.2707], zoom_start=12)
    
    # Center map on the average coordinates of the data
    m = folium.Map(location=[df.latitude.mean(), df.longitude.mean()], 
                   zoom_start=12, tiles='CartoDB dark_matter')
    
    # Add HeatMap layer based on crime counts
    heat_data = df[['latitude', 'longitude', 'crime_count']].values.tolist()
    HeatMap(heat_data, radius=15, blur=10, max_zoom=1).add_to(m)
    
    # Add colored circles for different Risk Levels
    colors = {'High': 'red', 'Medium': 'blue', 'Normal': 'green'}
    for _, row in df.iterrows():
        folium.Circle(
            location=[row['latitude'], row['longitude']],
            radius=300,
            color=colors.get(row['risk_level'], 'gray'),
            fill=True, 
            fill_opacity=0.4,
            popup=f"<b>{row['risk_level']} Risk</b><br>Area: {row['area']}<br>Crimes: {int(row['crime_count'])}"
        ).add_to(m)
    return m

def get_overview_data():
    engine = connect_db()
    return pd.read_sql("SELECT crime_description, crime_domain, date_of_occurrence FROM crimes", engine)


def get_daily_summary():
    engine = connect_db()
    query_today = text("SELECT COUNT(*) FROM crimes WHERE date(date_reported) = CURRENT_DATE")
    query_week = text("SELECT COUNT(*) FROM crimes WHERE date_part('week', date_reported) = date_part('week', CURRENT_DATE)")
    query_risk = text("SELECT COUNT(*) FROM risk_level_history WHERE risk_level = 'High' AND calculation_date = (SELECT MAX(calculation_date) FROM risk_level_history)")
    with engine.connect() as conn:
        today = conn.execute(query_today).scalar()
        week = conn.execute(query_week).scalar()
        risk = conn.execute(query_risk).scalar()
    return today, week, risk


@st.cache_data
def get_unique_values(column):
    engine = connect_db()
    try: return pd.read_sql(f"SELECT DISTINCT {column} FROM crimes ORDER BY {column}", engine)[column].tolist()
    except: return []


def get_filtered_crimes(filters):
    engine = connect_db()
    query = "SELECT area, pincode, crime_description, station_code, date_of_occurrence FROM crimes WHERE 1=1"
    params = {}
    if filters.get('area'):
        query += " AND area IN :areas"; params['areas'] = tuple(filters['area'])
    if filters.get('crime'):
        query += " AND crime_description IN :crimes"; params['crimes'] = tuple(filters['crime'])
    if filters.get('pincode'):
        query += " AND pincode IN :pins"; params['pins'] = tuple(filters['pincode'])
    if filters.get('station'):
        query += " AND station_code IN :stations"; params['stations'] = tuple(filters['station'])
    query += " ORDER BY date_of_occurrence DESC LIMIT 1000"
    return pd.read_sql(text(query), engine, params=params)


# ==========================================
# 5. PATROL PLANNING (CITY & STATION)
# ==========================================

class GeneticPatrolOptimizer:
    """The Genetic Algorithm engine for route optimization"""
    """
    WHAT: An evolutionary algorithm for route optimization.
    HOW: Mimics natural selection (Crossover/Mutation) to find the best path.
    WHY: Standard 'Shortest Path' algorithms don't prioritize risk. This GA does.
    """
    def __init__(self, points, names, risk_scores, start_coords):
        self.points = [list(start_coords)] + points
        self.names = ["BASE STATION"] + names
        # Base station has 0 risk penalty
        self.risk_scores = [0] + risk_scores  
        self.pop_size = 50
        self.generations = 100
        self.mutation_rate = 0.1

    def _calculate_route_score(self, individual):
        """Fitness Function: Prioritizes shorter distance AND high-risk areas first"""
        """
        WHAT: The 'Fitness Function'.
        HOW: Calculates (1 / Distance + Risk Penalty).
        WHY: This is the 'Better Proposed Model'. It forces the AI to prioritize visiting HIGH RISK zones first, even if they are slightly further away.
        """
        total_dist = 0
        risk_priority_score = 0
        
        # Build full route indices including return to base
        full_route = [0] + individual
        
        for i in range(len(full_route) - 1):
            p1, p2 = self.points[full_route[i]], self.points[full_route[i+1]]
            # Manhattan distance calculation
            total_dist += abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])
            
            # Risk Penalty: If High Risk (score 3) is visited LATER in the route, 
            # the penalty is higher. This forces the GA to put High Risk at the start.
            node_risk = self.risk_scores[full_route[i+1]]
            risk_priority_score += (node_risk * i) 
            
        # Fitness is the inverse of cost (Distance + Penalty)
        return 1 / (total_dist * 111 + risk_priority_score + 1e-6)

    def evolve(self):
        """
        WHAT: Runs the optimization loop.
        HOW: 1. Create random routes. 2. Rank by fitness. 3. Breed the best. 4. Mutate to find new paths.
        WHY: Effectively solves the 'Traveling Salesman Problem' for police patrols.
        """
        num_stops = len(self.points) - 1
        
        # --- FIX 1: Safety check for small clusters ---
        if num_stops == 0:
            return pd.DataFrame(), 0
        if num_stops == 1:
            best_indices = [0, 1]
            route_data = [{'area': self.names[i], 'latitude': self.points[i][0], 'longitude': self.points[i][1]} for i in best_indices]
            dist = abs(self.points[0][0] - self.points[1][0]) + abs(self.points[0][1] - self.points[1][1])
            return pd.DataFrame(route_data), dist * 111

        # Initial population
        population = [random.sample(range(1, num_stops + 1), num_stops) for _ in range(self.pop_size)]
        
        for _ in range(self.generations):
            population = sorted(population, key=lambda x: self._calculate_route_score(x), reverse=True)
            new_gen = population[:10]
            
            while len(new_gen) < self.pop_size:
                parent1, parent2 = random.choice(population[:20]), random.choice(population[:20])
                cut = random.randint(0, num_stops - 1)
                child = parent1[:cut] + [p for p in parent2 if p not in parent1[:cut]]
                
                # --- FIX 2: Check population size before sampling ---
                if random.random() < self.mutation_rate and num_stops > 1:
                    idx1, idx2 = random.sample(range(num_stops), 2)
                    child[idx1], child[idx2] = child[idx2], child[idx1]
                new_gen.append(child)
            population = new_gen
            
        best_indices = [0] + population[0]
        route_data = [{'area': self.names[i], 'latitude': self.points[i][0], 'longitude': self.points[i][1]} for i in best_indices]
        
        final_dist = sum(abs(self.points[best_indices[i]][0] - self.points[best_indices[i+1]][0]) + 
                         abs(self.points[best_indices[i]][1] - self.points[best_indices[i+1]][1]) 
                         for i in range(len(best_indices)-1))
        
        return pd.DataFrame(route_data), final_dist * 111
    
def get_station_coords(station_code, pincode):
    engine = connect_db()
    try:
        with engine.connect() as conn:
            if station_code:
                res = conn.execute(text("SELECT AVG(latitude), AVG(longitude) FROM crimes WHERE station_code = :s AND longitude > 79"), {"s": station_code}).fetchone()
                if res and res[0]: return res[0], res[1]
            if pincode:
                res = conn.execute(text("SELECT AVG(latitude), AVG(longitude) FROM crimes WHERE pincode = :p AND longitude > 79"), {"p": pincode}).fetchone()
                if res and res[0]: return res[0], res[1]
    except Exception as e: print(f"Error coords: {e}")
    return None


def solve_tsp(start_coords, df_zones):
    """
    New solve_tsp: Uses Genetic Algorithm to prioritize High-Risk zones 
    based on Random Forest severity output.
    """
    if df_zones.empty:
        return pd.DataFrame(), 0
        
    # Translate text risk levels to numerical weights for the GA
    risk_map = {'High': 3, 'Medium': 2, 'Normal': 1}
    # If the column doesn't exist yet, default to Normal (1)
    if 'risk_level' in df_zones.columns:
        risk_scores = df_zones['risk_level'].map(risk_map).fillna(1).tolist()
    else:
        risk_scores = [1] * len(df_zones)
    
    points = df_zones[['latitude', 'longitude']].values.tolist()
    names = df_zones['area'].tolist()
    
    # Run the Optimizer
    optimizer = GeneticPatrolOptimizer(points, names, risk_scores, start_coords)
    return optimizer.evolve()

def generate_multi_route_map(routes, start):
    m = folium.Map(location=start, zoom_start=13, tiles='CartoDB dark_matter')
    folium.Marker(start, popup="<b>BASE</b>", icon=folium.Icon(color='white', icon='shield', prefix='fa')).add_to(m)
    colors = ['#3b82f6', '#22c55e', '#f59e0b', '#8b5cf6', '#ef4444']
    for i, (unit, data) in enumerate(routes.items()):
        color = colors[i % len(colors)]
        coords = data['route'][['latitude', 'longitude']].values.tolist()
        folium.PolyLine(coords, color=color, weight=4, opacity=0.8, tooltip=unit).add_to(m)
        for idx, row in data['route'].iloc[1:].iterrows():
            folium.CircleMarker([row['latitude'], row['longitude']], radius=6, color=color, fill=True, popup=f"<b>{unit}</b><br>{row['area']}").add_to(m)
    return m


def get_high_risk_zones():
    engine = connect_db()
    return pd.read_sql("SELECT area, pincode, latitude, longitude FROM risk_level_history WHERE risk_level IN ('High') AND calculation_date = (SELECT MAX(calculation_date) FROM risk_level_history) AND longitude > 79", engine)


def calculate_multi_patrol_routes(start_coords, num_units):
    """
    WHAT: Splits city hotspots among multiple patrol cars.
    HOW: Uses K-Means (kmeans2) to divide the city into equal territories based on crime density.
    WHY: Resource allocation. Ensures cars don't overlap and all hotspots are covered efficiently.
    """
    zones = get_high_risk_zones()
    if zones.empty: return {}
    zones = zones.dropna(subset=['latitude', 'longitude'])
   
    if num_units == 1 or len(zones) < num_units:
        r, d = solve_tsp(start_coords, zones)
        return {"Patrol Unit 1": {'route': r, 'dist': d}}


    coords = zones[['latitude', 'longitude']].values
    centroids, labels = kmeans2(coords, num_units, minit='points')
    routes = {}
    for i in range(num_units):
        cluster = zones.iloc[np.where(labels == i)[0]].reset_index(drop=True)
        if cluster.empty: continue
        r, d = solve_tsp(start_coords, cluster)
        routes[f"Patrol Unit {i+1}"] = {'route': r, 'dist': d}
    return routes


# --- STATION LOGIC ---
def get_station_options():
    engine = connect_db()
    try: return pd.read_sql("SELECT DISTINCT station_code FROM crimes ORDER BY station_code", engine)['station_code'].tolist()
    except: return []


def analyze_station_timings(station_code):
    engine = connect_db()
    try:
        query = text("SELECT EXTRACT(HOUR FROM time_of_occurrence) as hour FROM crimes WHERE station_code = :s")
        df = pd.read_sql(query, engine, params={"s": station_code})
        if df.empty: return "Flexible"
        hourly_counts = df['hour'].value_counts().reindex(range(24), fill_value=0).sort_index()
        max_crimes = -1; best_start = 0
        for h in range(24):
            curr = sum(hourly_counts[(h + i) % 24] for i in range(4))
            if curr > max_crimes: max_crimes = curr; best_start = h
        return f"Focus: {best_start:02d}:00 - {(best_start+4)%24:02d}:00"
    except: return "Standard"


def get_station_high_risk_zones(station_code):
    engine = connect_db()
    query = text("""
        SELECT DISTINCT h.area, h.pincode, h.latitude, h.longitude
        FROM risk_level_history h
        JOIN crimes c ON h.pincode = c.pincode
        WHERE h.risk_level = 'High'
        AND c.station_code = :s
        AND h.calculation_date = (SELECT MAX(calculation_date) FROM risk_level_history)
        AND h.longitude > 79
    """)
    return pd.read_sql(query, engine, params={"s": station_code})


def save_patrol_feedback(station, p_type, time_sugg, rating):
    try:
        with connect_db().begin() as c: c.execute(text("INSERT INTO patrol_feedback (station_code, patrol_type, suggested_time, user_rating, timestamp) VALUES (:s, :p, :t, :r, NOW())"), {"s": station, "p": p_type, "t": time_sugg, "r": rating})
    except: return False


def calculate_station_routes(station_code, num_units):
    zones = get_station_high_risk_zones(station_code)
    if zones.empty: return {}, zones
    start_coords = get_station_coords(station_code, None)
    if not start_coords: return {}, zones


    avail = len(zones)
    eff_units = min(num_units, avail)
   
    if eff_units <= 1:
        r, d = solve_tsp(start_coords, zones)
        return {"Patrol Unit 1": {'route': r, 'dist': d}}, zones


    coords = zones[['latitude', 'longitude']].values
    try:
        centroids, labels = kmeans2(coords, eff_units, minit='points')
        if len(np.unique(labels)) < eff_units: raise ValueError
        routes = {}
        for i in range(eff_units):
            cluster = zones.iloc[np.where(labels == i)[0]].reset_index(drop=True)
            if cluster.empty: continue
            r, d = solve_tsp(start_coords, cluster)
            routes[f"Patrol Unit {i+1}"] = {'route': r, 'dist': d}
    except:
        # Fallback split
        zones_sorted = zones.sort_values('latitude')
        chunks = np.array_split(zones_sorted, eff_units)
        routes = {}
        for i, cluster in enumerate(chunks):
            if cluster.empty: continue
            r, d = solve_tsp(start_coords, cluster)
            routes[f"Patrol Unit {i+1}"] = {'route': r, 'dist': d}
           
    return routes, zones


#NOTES
def save_note(u, n):
    """
    WHAT: Saves tactical notes to the commander_notes table.
    HOW: Uses a transaction block to ensure data is committed.
    """
    engine = connect_db()
    try:
        # Use .begin() to ensure the INSERT is committed to the database
        with engine.begin() as conn: 
            conn.execute(
                text("INSERT INTO commander_notes (officer_name, note_text, created_at) VALUES (:u, :n, NOW())"), 
                {"u": u, "n": n}
            )
        
        # Log the action in system_logs
        log_event(u, "Commander", "NOTE_CREATED", f"Note saved: {n}")
        
    except Exception as e: 
        # CHECK YOUR TERMINAL FOR THIS ERROR MESSAGE
        print(f"Note Save Error: {e}")

def get_notes(u):
    try: return pd.read_sql(text("SELECT * FROM commander_notes WHERE officer_name = :u ORDER BY created_at DESC"), connect_db(), params={"u":u})
    except: return pd.DataFrame()

# def delete_note(id):
#     try:
#         with connect_db().begin() as c: c.execute(text("DELETE FROM commander_notes WHERE id = :id"), {"id":id})
#     except: pass
def delete_note(note_id, u):
    """
    WHAT: Deletes a specific note and creates an audit trail entry.
    WHY: Required for system accountability in predictive policing.
    """
    engine = connect_db()
    try:
        with engine.begin() as conn: 
            # Execute the deletion using the unique ID
            conn.execute(
                text('DELETE FROM commander_notes WHERE id = :id'), 
                {"id": note_id}
            )
        
        # NEW: Log the deletion event, including the ID of the note removed
        log_event(u, "Commander", "NOTE_DELETED", f"Officer deleted tactical note ID: {note_id}")
        return True
    except Exception as e:
        print(f"Delete Error: {e}")
        return False
