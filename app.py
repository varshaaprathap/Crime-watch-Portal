
import streamlit as st
from streamlit_folium import st_folium
import analysis
import pandas as pd
import bcrypt
import altair as alt
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os
import style_utils 
import ui_components  
import ui_components

load_dotenv()

# WHAT: Sets the browser tab title, icon, and forces the layout to use the full screen width.
st.set_page_config(page_title="Police Command Center", page_icon="👮", layout="wide")

# #def main():
#     #WHAT: The main execution function for the dashboard.
#     #WHY: Encapsulates all UI logic and styling in one place.
#     # WHAT: Forces the app to use Times New Roman and specific font sizes.
#     # HOW: Injects raw HTML/CSS into the Streamlit frontend.
#     # WHY: Provides a professional, academic, and highly readable look for project demonstrations.
#     st.markdown("""
#     <style>
#         /* 1. Global Font & Size Override */
#         @import url('https://fonts.googleapis.com/css2?family=Tinos&display=swap');

#         html, body, [class*="st-"], .main, .stApp, p, div, label, span, button {
#             font-family: 'Times New Roman', Times, serif !important;
#             font-size: 20px !important; /* Base size for all content */
#         }

#         /* 2. Specific Sidebar Override (Often missed) */
#         [data-testid="stSidebar"] * {
#             font-family: 'Times New Roman', Times, serif !important;
#             font-size: 18px !important;
#         }

#         /* 3. Heading Hierarchy */
#         h1 {
#             font-size: 48px !important;
#             font-weight: 800 !important;
#             margin-bottom: 20px !important;
#         }
#         h2 {
#             font-size: 38px !important;
#             font-weight: 700 !important;
#             color: #1E3A8A !important; /* Dark Blue for professional look */
#         }
#         h3 {
#             font-size: 30px !important;
#             font-weight: 600 !important;
#         }

#         /* 4. Dataframe and Table Text */
#         .stTable, .stDataFrame, [data-testid="stTable"] td {
#             font-size: 18px !important;
#         }

#         /* 5. Metrics Size (Today/Week counts) */
#         [data-testid="stMetricValue"] {
#             font-size: 32px !important;
#         }
#         [data-testid="stMetricLabel"] {
#             font-size: 22px !important;
#         }
#     </style>
# """, unsafe_allow_html=True)
    
# --- Secure Login Logic ---
def check_login(username, password):
    """
    WHAT: Validates user credentials against the database.
    HOW: Fetches the hashed password from the DB and uses bcrypt.checkpw to verify it.
    WHY: Security. Ensures only authorized personnel can access sensitive crime data.
    """
    try:
        engine = create_engine(os.getenv("DB_URL"))
        with engine.connect() as conn:
            query = text("SELECT password_hash, full_name, role FROM users WHERE username=:u")
            result = conn.execute(query, {"u": username}).fetchone()
            if result and bcrypt.checkpw(password.encode('utf-8'), result[0].encode('utf-8')):
                return True, result[1], result[2]
    except Exception as e:
        st.error(f"Login Error: {e}")
    return False, None, None

# --- AUTHENTICATION FLOW ---
# IF: User is not logged in, show the Login Form.
# ELSE: Show the Dashboard.
if 'authenticated' not in st.session_state:
    st.session_state['authenticated'] = False


# --- Render Login or Dashboard ---
if not st.session_state['authenticated']:
    ui_components.render_login_page(check_login)
else:
    ui_components.apply_global_styles()
    # --- 
    # ui_components.apply_global_styles() Dashboard ---
    # --- SIDEBAR NAVIGATION ---
    # WHAT: The main control panel for the app.
    # HOW: Uses Role-Based Access Control (RBAC) to show different menus to different users.
    with st.sidebar:
        st.title(f"{st.session_state['user']}")
        user_role = st.session_state['role']
        st.caption(f"Role: {user_role}")
       
        # Navigation
        if user_role == "Patrol Officer":
             options = ["Patrol Plan"]
        elif user_role in ["Officer", "Analyst", "Commander"]:
            options = ["Predictive Analytics", "Hotspot Map", "FIR Upload", "Patrol Plan"]
        elif user_role == "Admin":
            options = ["Predictive Analytics", "Hotspot Map", "FIR Upload", "Patrol Plan", "Manage Users"]
        else:
            options = ["Predictive Analytics"]
           
        page = st.radio("Dashboard", options)
       
        st.markdown("---")
       
        if user_role != "Patrol Officer":
            with st.expander("📝 My Past Notes", expanded=True):
                my_notes = analysis.get_notes(st.session_state['username'])
                if not my_notes.empty:
                    for index, row in my_notes.iterrows():
                        note_date = pd.to_datetime(row['created_at']).strftime('%b %d, %H:%M')
                        st.caption(f"📅 {note_date}")
                        st.info(row['note_text'])
                        if st.button("🗑️ Delete", key=f"del_{row['id']}"):
                            analysis.delete_note(row['id'], st.session_state['username'])
                            st.rerun()
                        st.markdown("---")
                else:
                    st.write("No saved notes.")


        st.markdown("---")
        if st.button("Logout"):
            st.session_state['authenticated'] = False
            # Clear all plan states on logout
            if 'city_plan' in st.session_state: del st.session_state['city_plan']
            if 'station_plan' in st.session_state: del st.session_state['station_plan']
            st.rerun()


    # --- TAB 1: Predictive Analytics ---
    
    if page == "Predictive Analytics":
        st.header("📊 System Overview & AI Forecast")
        st.markdown("This dashboard utilizes historical crime data to identify patterns and forecast potential hotspots.")
        
        # --- 1. Top Level Metrics (Today/Week) ---
        # 1. METRICS: Fetches Today/Week counts from analysis.py
        today_cnt, week_cnt, risk_cnt = analysis.get_daily_summary()
        
        m1, m2, m3 = st.columns(3)
        m1.metric("FIRs Filed Today", today_cnt)
        m2.metric("FIRs This Week", week_cnt)
        m3.metric("High Risk Zones", risk_cnt)
        
        st.divider()

        # --- 2. Future Risk Analysis (Random Forest Forecasts) ---
        # 2. RANDOM FOREST FORECAST: Shows the AI's prediction for the future.
        st.subheader("🤖 AI Future Risk Analysis (Random Forest)")
        
        with st.spinner("Generating AI Forecasts..."):
            next_day, next_week = analysis.predict_future_risk()

        if not next_day.empty:
            st.error(f"🌅 **Next Day Forecast:** High Risk Alert: {len(next_day)} zones predicted.")
            st.table(next_day)
        
        if not next_week.empty:
            with st.expander("📅 Next Week Outlook (Detailed AI Predictions)"):
                st.dataframe(next_week, width='stretch')
        
        st.divider()

        # --- 3. Historical Data Visualization (Side-by-Side) ---
        # 3. VISUALIZATIONS: Uses Altair to create side-by-side charts.
        data = analysis.get_overview_data()
        if not data.empty:
            st.subheader("📈 Historical Crime Distribution")
            
            # Create two columns for charts
            chart_col1, chart_col2 = st.columns(2)
            
            with chart_col1:
                st.write("**1. Crime Frequency Analysis**")
                chart_data = data['crime_description'].value_counts().reset_index()
                chart_data.columns = ['Crime Type', 'Count']
                
                # Using a horizontal bar chart for better readability in side-by-side view
                bar_chart = alt.Chart(chart_data.head(10)).mark_bar().encode(
                    x='Count:Q',
                    y=alt.Y('Crime Type:N', sort='-x'),
                    color=alt.value('#3b82f6'),
                    tooltip=['Crime Type', 'Count']
                ).properties(height=300).interactive()
                st.altair_chart(bar_chart, use_container_width=True)

            with chart_col2:
                st.write("**2. Crime Domain Distribution**")
                pie_data = data['crime_domain'].value_counts().reset_index()
                pie_data.columns = ['Domain', 'Count']
                
                pie_chart = alt.Chart(pie_data).mark_arc(innerRadius=60).encode(
                    theta='Count:Q',
                    color='Domain:N',
                    tooltip=['Domain', 'Count']
                ).properties(height=300)
                st.altair_chart(pie_chart, use_container_width=True)

            st.divider()
            
            # --- 4. AI Decision Drivers ---
            st.subheader("🎯 AI Decision Drivers (Feature Importance)")
            st.markdown("This chart shows which factors the **Random Forest Model** prioritizes when predicting risk.")
            
            importance_df = analysis.get_feature_importance()
            if not importance_df.empty:
                feat_chart = alt.Chart(importance_df).mark_bar().encode(
                    x=alt.X('Importance:Q', title='Contribution to Prediction'),
                    y=alt.Y('Feature:N', sort='-x', title='Feature Name'),
                    color=alt.Color('Importance:Q', scale=alt.Scale(scheme='viridis'), legend=None),
                    tooltip=['Feature', 'Importance']
                ).properties(height=300).interactive()
                
                st.altair_chart(feat_chart, use_container_width=True)
                st.info("💡 **Observation:** If 'Hour' is high, the model has learned that crime in Chennai is highly time-dependent.")
            else:
                st.warning("Model must be trained first to generate importance data.")

            st.divider()
            
            # --- 5. Commander's Notes ---
            st.subheader("📝 Commander's Notes")
            with st.form("notes_form"):
                new_note = st.text_area("Enter notes here...", height=100)
                if st.form_submit_button("Save Note") and new_note:
                    analysis.save_note(st.session_state['username'], new_note)
                    st.success("Note saved!")
                    st.rerun()
        else:
            st.info("No data found.")

    # --- TAB 2: HOTSPOT MAP ---
    elif page == "Hotspot Map":
        st.header("📍 Real-time Risk Map")
        st.markdown("An interactive Folium map showing current crime density. Allows users to visually explore the geography of risk in Chennai.")
        with st.spinner("Loading map..."):
            df = analysis.get_latest_map_data()
            if not df.empty:
                m = analysis.generate_map(df)
                st_folium(m, width=1000, height=500)
                st.caption("🔴 High Risk | 🔵 Medium Risk | 🟣 Normal Risk")
            else:
                st.warning("No data available.")


        st.divider()
        st.subheader("🔍 Detailed View")
        c1, c2, c3, c4 = st.columns(4)
        with c1: areas = st.multiselect("Select Area", analysis.get_unique_values("area"))
        with c2: crimes = st.multiselect("Select Crime Type", analysis.get_unique_values("crime_description"))
        with c3: pins = st.multiselect("Select Pincode", analysis.get_unique_values("pincode"))
        with c4: stations = st.multiselect("Select Station", analysis.get_unique_values("station_code"))
           
        filters = {'area': areas, 'crime': crimes, 'pincode': pins, 'station': stations}
        filtered_df = analysis.get_filtered_crimes(filters)
        if not filtered_df.empty: st.dataframe(filtered_df, width='stretch')
        else: st.info("No records match.")

    # --- TAB 3: FIR UPLOAD ---
    elif page == "FIR Upload":
        st.header("📂 Upload New FIR")
        st.markdown("The entry point for new data, where Users upload PDFs; the system parses them and triggers AI retraining." \
        "Ensures the system stays updated with real-time field reports ")

        tab_single, tab_bulk = st.tabs(["Single PDF Upload", "Bulk CSV Upload"])
       
        with tab_single:
            pdf_buffer = analysis.generate_fir_template_pdf()
            st.download_button("📄 Download Template", pdf_buffer, "fir_template.pdf", "application/pdf")
            uploaded = st.file_uploader("Choose PDF", type="pdf")
            
            if uploaded and st.button("Process PDF"):
                # Updated spinner message to reflect the ML retraining
                with st.spinner("Extracting Data & Retraining AI Model..."):
                    new_data = analysis.extract_data_from_pdf(uploaded)
                    if new_data:
                        st.subheader("📝 Extracted Data Review")
                        st.json(new_data)
                        
                        if new_data.get('pincode'):
                            lookup = analysis.get_pincode_lookup()
                            if str(new_data['pincode']) in lookup:
                                # Assign coordinates based on pincode
                                new_data['latitude'], new_data['longitude'] = lookup[str(new_data['pincode'])]
                                
                                # This function call now handles: 
                                # 1. Saving to DB 2. Updating Risk Labels 3. Retraining Random Forest
                                analysis.run_full_analysis(new_data)
                                
                                st.success("✅ Success! Database updated and Random Forest model retrained with new data.")
                                
                                # Clear cache so the 'Hotspot Map' and 'Predictions' refresh immediately
                                st.cache_data.clear()
                                
                                # Short pause to show success before refreshing
                                st.balloons()
                            else: 
                                st.error("Geocoding Failed: Pincode not recognized in historical coordinates.")
                        else: 
                            st.error("No Pincode found in the uploaded FIR.")
                    else: 
                        st.error("Extraction Failed: Could not read data from PDF.")


        with tab_bulk:
            st.info("Upload CSV for bulk entry.")
            cols = ['report_number', 'date_reported', 'date_of_occurrence', 'time_of_occurrence', 'city', 'crime_code', 'crime_description', 'victim_age', 'victim_gender', 'weapon_used', 'crime_domain', 'police_deployed', 'case_closed', 'date_case_closed', 'area', 'pincode', 'station_code']
            csv_temp = pd.DataFrame(columns=cols).to_csv(index=False).encode('utf-8')
            st.download_button("Download CSV Template", csv_temp, "bulk_fir_template.csv", "text/csv")
           
            up_csv = st.file_uploader("Choose CSV", type="csv")
            if up_csv and st.button("Process Bulk"):
                with st.spinner("Processing..."):
                    s, m = analysis.process_bulk_csv(up_csv)
                    if s: st.success(m); st.cache_data.clear()
                    else: st.error(m)

    # --- TAB 5: PATROL PLAN (UPDATED WITH INTERACTIVE SELECTION) ---
    elif page == "Patrol Plan":
        st.header("🚓 AI Patrol Route Planner")
        st.markdown("Uses Genetic Algorithm (GA) to generate patrol routes."
        "Takes High Risk zones and evolves the most efficient path"
        "This is the 'Actionable' part of the project—converting data into a plan.")
        
        # Initialize session states
        if 'city_plan' not in st.session_state: st.session_state['city_plan'] = None
        if 'station_plan' not in st.session_state: st.session_state['station_plan'] = None


        tab_city, tab_station = st.tabs(["City-Wide Planner", "Station-Wise Planner"])
       
        # --- 1. CITY WIDE PLANNER ---
        with tab_city:
            st.info("Generates multi-vehicle routes covering ALL High Risk zones in the city.")
            city_stations = analysis.get_station_options()
           
            with st.form("city_form"):
                cc1, cc2 = st.columns(2)
                with cc1: c_station = st.selectbox("Start Station", city_stations)
                with cc2: c_num = st.number_input("Total City Units", 1, 20, 5)
                c_gen = st.form_submit_button("Generate City Routes")
           
            if c_gen:
                with st.spinner("Optimizing..."):
                    start = analysis.get_station_coords(c_station, None)
                    if start is None: st.error("Station not found.")
                    else:
                        routes = analysis.calculate_multi_patrol_routes(start, c_num)
                        st.session_state['city_plan'] = {'routes': routes, 'start': start} if routes else None


            # --- INTERACTIVE DISPLAY (CITY) ---
            if st.session_state['city_plan']:
                data = st.session_state['city_plan']
                all_routes = data['routes']
               
                st.divider()
                st.subheader("🗺️ Tactical Map")
               
                # --- SELECTOR ---
                route_options = ["All Units"] + list(all_routes.keys())
                selected_route = st.selectbox("🎯 Focus on Route:", route_options, key="city_selector")
               
                # Filter Data Based on Selection
                if selected_route == "All Units":
                    display_routes = all_routes
                    st.info(f"Showing overview for all {len(all_routes)} units.")
                else:
                    display_routes = {selected_route: all_routes[selected_route]}
                    st.success(f"Focused view: {selected_route}")


                # Render Map
                m = analysis.generate_multi_route_map(display_routes, data['start'])
                st_folium(m, width=1000, height=500)
               
                # Render Details
                st.subheader("📋 Route Descriptions")
                if selected_route == "All Units":
                    # Show summary cards for all
                    cols = st.columns(len(all_routes))
                    for idx, (unit, r_data) in enumerate(all_routes.items()):
                        col_idx = idx % 3 # Wrap columns if many units
                        if idx > 0 and idx % 3 == 0: cols = st.columns(3) # Create new row of cols
                        with cols[col_idx]:
                            with st.expander(f"{unit} (Click to Expand)", expanded=False):
                                st.metric("Distance", f"{r_data['dist']:.2f} km")
                                st.write("**Coverage:**")
                                for i, area in enumerate(r_data['route']['area']):
                                    st.caption(f"{i+1}. {area}")
                else:
                    # Show detailed view for single unit
                    r_data = all_routes[selected_route]
                    c1, c2 = st.columns([1, 2])
                    with c1:
                        st.metric(f"{selected_route} Total Distance", f"{r_data['dist']:.2f} km")
                        
                        # --- START NEW CODE ---
                        # 1. Get risk counts for this route
                        patrol_points = r_data['route'][r_data['route']['area'] != "BASE STATION"]
                        risk_summary = analysis.get_latest_map_data()
                        merged_route = patrol_points.merge(risk_summary[['area', 'risk_level']], on='area', how='left')
                        counts = merged_route['risk_level'].value_counts()
                        
                        # 2. Display as metrics
                        st.write("---")
                        st.write("**AI Risk Coverage:**")
                        st.write(f"🔴 High Risk: **{counts.get('High', 0)}**")
                        st.write(f"🔵 Medium Risk: **{counts.get('Medium', 0)}**")

        # --- 2. STATION WISE PLANNER ---
        with tab_station:
            st.info("Plan routes specifically for your Station's jurisdiction.")
            stations = analysis.get_station_options()
           
            if not stations: st.error("No stations found.")
            else:
                s_col1, s_col2, s_col3 = st.columns(3)
                with s_col1: sel_station = st.selectbox("Select Station", stations)
                with s_col2: s_type = st.selectbox("Patrol Type", ["Vehicle", "Foot", "Mixed"], key="s_type")
                with s_col3: s_num = st.number_input("Units", 1, 5, 2, key="s_num")
               
                if st.button("Analyze & Plan Station Route"):
                    with st.spinner("Analyzing..."):
                        timing = analysis.analyze_station_timings(sel_station)
                        routes, zones = analysis.calculate_station_routes(sel_station, s_num)
                        st.session_state['station_plan'] = {'routes': routes, 'zones': zones, 'timing': timing, 'station': sel_station, 'type': s_type, 'req_units': s_num}


                # --- INTERACTIVE DISPLAY (STATION) ---
                if st.session_state['station_plan']:
                    plan = st.session_state['station_plan']
                   
                    st.divider()
                   
                    # Optimization Warning
                    gen_count = len(plan['routes'])
                    req_count = plan.get('req_units', s_num)
                    if gen_count < req_count:
                        st.warning(f"⚠️ Optimization Note: You requested {req_count} units, but low risk density allowed for only {gen_count} optimal routes.")


                    # Intelligence Headers
                    i1, i2 = st.columns(2)
                    with i1:
                        st.markdown(f"### 🕒 Suggested Timing: **{plan['timing']}**")
                        st.caption("Based on historical peak hours.")
                    with i2:
                        if not plan['zones'].empty:
                            st.markdown(f"### ⚠️ Risk Status: **High ({len(plan['zones'])} Hotspots)**")
                        else:
                            st.markdown(f"### ✅ Risk Status: **Stable**")


                    if not plan['zones'].empty:
                        # --- SELECTOR ---
                        st.subheader("🗺️ Tactical Map")
                        all_routes = plan['routes']
                        route_opts = ["All Units"] + list(all_routes.keys())
                        sel_route = st.selectbox("🎯 Focus on Route:", route_opts, key="stn_selector")
                       
                        # Filter
                        if sel_route == "All Units":
                            disp_routes = all_routes
                        else:
                            disp_routes = {sel_route: all_routes[sel_route]}
                       
                        # Map
                        start_s = analysis.get_station_coords(plan['station'], None)
                        map_s = analysis.generate_multi_route_map(disp_routes, start_s)
                        st_folium(map_s, width=1000, height=500)
                       
                        # Details
                        st.subheader("📋 Route Descriptions")
                        if sel_route == "All Units":
                            # Summary Cards
                            cols = st.columns(len(all_routes))
                            for idx, (unit, r_data) in enumerate(all_routes.items()):
                                col_idx = idx % 3
                                if idx > 0 and idx % 3 == 0: cols = st.columns(3)
                                with cols[col_idx]:
                                    with st.expander(f"{unit} (Details)", expanded=True):
                                        st.metric("Distance", f"{r_data['dist']:.2f} km")
                                        st.dataframe(r_data['route'][['area']], hide_index=True)
                        else:
                            # Detailed Table
                            r_data = all_routes[sel_route]
                            c1, c2 = st.columns([1, 2])
                            with c1:
                                st.metric(f"{sel_route} Distance", f"{r_data['dist']:.2f} km")
                                st.info("Follow sequence strictly for optimal coverage.")
                            with c2:
                                st.write("#### 📍 Patrol Sequence")
                                step_df = pd.DataFrame({
                                    "Sequence": range(1, len(r_data['route']) + 1),
                                    "Patrol Point": r_data['route']['area']
                                })
                                st.table(step_df)
                       
                        st.divider()
                        st.write("### 🧠 Model Feedback")
                        fb1, fb2, fb3 = st.columns([1,1,4])
                        with fb1:
                            if st.button("👍 Correct"):
                                analysis.save_patrol_feedback(plan['station'], plan['type'], plan['timing'], "Positive")
                                st.toast("Feedback Saved.")
                        with fb2:
                            if st.button("👎 Wrong"):
                                analysis.save_patrol_feedback(plan['station'], plan['type'], plan['timing'], "Negative")
                                st.toast("Feedback Saved.")


    # --- TAB 6: MANAGE USERS ---
    elif page == "Manage Users":
        st.header("👮 User Management")
        st.markdown("User administrative controls. Securely manage who has access to the police system.")
        t1, t2 = st.tabs(["Create", "Manage"])
        with t1:
            with st.form("create_user"):
                c1, c2 = st.columns(2)
                with c1:
                    role = st.selectbox("Role", ["Officer", "Patrol Officer", "Commander", "Analyst", "Admin"])
                    u = st.text_input("Username", placeholder=f"{role}_Name")
                with c2:
                    n = st.text_input("Name")
                    p = st.text_input("Password", type="password")
                if st.form_submit_button("Create"):
                    s, m = analysis.create_new_user(u, p, n, role)
                    if s: st.success(m)
                    else: st.error(m)
        with t2:
            df = pd.read_sql("SELECT username, full_name, role FROM users", analysis.connect_db())
            st.dataframe(df)
           
            st.divider()
            st.subheader("🔑 Reset Password")
            rc1, rc2 = st.columns([3,1])
            with rc1:
                u_reset = st.selectbox("Select User", df['username'].tolist(), key="r_u")
                new_pw = st.text_input("New Password", type="password", key="r_p")
            with rc2:
                st.write("")
                st.write("")
                if st.button("Update"):
                    s, m = analysis.update_user_password(u_reset, new_pw)
                    if s: st.success(m)
                    else: st.error(m)
           
            st.divider()
            st.subheader("🗑️ Remove User")
            dc1, dc2 = st.columns([3,1])
            with dc1:
                current_user = st.session_state.get('username')
                del_opts = df[df['username'] != current_user]['username'].tolist() if current_user else []
                u_del = st.selectbox("Select User", del_opts, key="d_u") if del_opts else None
            with dc2:
                st.write("")
                if st.button("Delete", disabled=(u_del is None)):
                    if analysis.delete_user(u_del): st.success("Deleted"); st.rerun()
                    else: st.error("Error")