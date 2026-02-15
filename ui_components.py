# import streamlit as st
# import altair as alt

# def render_login_page(check_login_func):
#     # 1. Cleaned up CSS for the Split-Screen Background
#     st.markdown("""
#         <style>
#             /* Create the 50/50 split background */
#             .stApp {
#                 background: linear-gradient(to right, #1e3a8a 50%, white 50%) !important;
#                 background-attachment: fixed !important;
#             }

#             /* Hide default Streamlit headers */
#             header, [data-testid="stHeader"] { visibility: hidden; }
            
#             /* Remove extra padding from the top of the page */
#             .block-container {
#                 padding-top: 5rem !important;
#             }

#             /* Style for the branding text */
#             .branding-side {
#                 color: white;
#                 padding-right: 50px;
#             }
            
#             .branding-side h1 { 
#                 color: white !important; 
#                 font-weight: 800 !important; 
#                 font-size: 3.2rem !important;
#                 margin-bottom: 10px !important;
#             }

#             /* Container for the Login Box to ensure it sits higher */
#             .login-wrapper {
#                 background-color: white;
#                 padding: 30px;
#                 border-radius: 12px;
#                 box-shadow: 0 10px 25px rgba(0,0,0,0.1);
#                 border: 1px solid #e2e8f0;
#             }
#         </style>
#     """, unsafe_allow_html=True)

#     # 2. Split-Screen Layout (Side-by-Side)
#     col_left, col_right = st.columns([1.1, 1], gap="large")

#     with col_left:
#         # Left side content
#         st.markdown("""
#             <div class="branding-side">
#                 <img src="https://img.icons8.com/fluency/144/shield.png" width="100">
#                 <h1>CrimeWatch Portal</h1>
#                 <p style="font-size: 20px; color: #cbd5e1; line-height: 1.4;">
#                     Advanced crime analytics and patrol management system for law enforcement
#                 </p>
#                 <br>
#                 <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px; color: white; font-weight: 500;">
#                     <div>🔹 Real-time Hotspot Mapping</div>
#                     <div>🔹 Predictive Analytics</div>
#                     <div>🔹 FIR Management</div>
#                     <div>🔹 Patrol Optimization</div>
#                 </div>
#             </div>
#         """, unsafe_allow_html=True)

#     with col_right:
#         # Right side: Login Form
#         # We wrap the login form in a standard Streamlit container for better alignment
#         st.markdown("<h2 style='text-align: center; margin-top: 0; color: #1e293b;'>Welcome Back</h2>", unsafe_allow_html=True)
#         st.markdown("<p style='text-align: center; color: #64748b; margin-bottom: 25px;'>Sign in to access the command center</p>", unsafe_allow_html=True)
        
#         # Using a border=True container replaces the custom 'login-wrapper' div for better Streamlit compatibility
#         with st.container(border=True):
#             user = st.text_input("Username", placeholder="Enter your username", key="login_user")
#             pw = st.text_input("Password", type="password", placeholder="Enter your password", key="login_pw")
            
#             st.markdown("<br>", unsafe_allow_html=True)
            
#             if st.button("Access Command Center ›", use_container_width=True, type="primary"):
#                 valid, name, role = check_login_func(user, pw)
#                 if valid:
#                     st.session_state['authenticated'] = True
#                     st.session_state['user'] = name
#                     st.session_state['username'] = user
#                     st.session_state['role'] = role
#                     st.rerun()
#                 else:
#                     st.error("Invalid Credentials")
            
#             st.markdown("<p style='text-align: center; font-size: 11px; color: #94a3b8; margin-top: 15px;'>🔒 Secure login • All access is monitored and logged</p>", unsafe_allow_html=True)
        
#         # System status footer
#         st.markdown("<p style='text-align: center; color: #94a3b8; margin-top: 40px; font-size: 12px;'>● System Online • v2.4.1</p>", unsafe_allow_html=True)


import streamlit as st
import altair as alt


def render_login_page(check_login_func):
    # 1. Cleaned up CSS for the Split-Screen Background
    st.markdown("""
        <style>
            /* Updated 50/50 split background with #162e4a */
            .stApp {
                background: linear-gradient(
                    to right, 
                    #162e4a 50%, 
                    hsl(215, 25%, 97%) 50%
                ) !important;
                background-attachment: fixed !important;
            }

            /* Hide default Streamlit headers for a portal feel */
            header, [data-testid="stHeader"] { visibility: hidden; }
            
            /* Center content and remove standard padding */
            .block-container {
                padding-top: 5rem !important;
            }

            /* Branding Side Text Hierarchy */
            .branding-side {
                color: white;
                padding-right: 50px;
            }
            
            .branding-side h1 { 
                color: white !important; 
                font-family: 'Inter', sans-serif !important;
                font-weight: 800 !important; 
                font-size: 3.2rem !important;
                margin-bottom: 10px !important;
            }
            
            .branding-side p {
                color: hsl(215, 25%, 90%) !important;
                font-size: 20px;
                line-height: 1.4;
            }

            /* Login Card: Pure white with Rounded Corners and Soft Shadows */
            [data-testid="stVerticalBlockBorderWrapper"] > div {
                background-color: white !important;
                padding: 40px !important;
                border-radius: 0.75rem !important; /* rounded-lg */
                box-shadow: 0 10px 25px rgba(0,0,0,0.1) !important; /* shadow-lg */
                border: 1px solid #e2e8f0 !important;
            }
        </style>
    """, unsafe_allow_html=True)

    # 2. Split-Screen Layout (Side-by-Side)
    col_left, col_right = st.columns([1.1, 1], gap="large")

    with col_left:
        # Left side content
        st.markdown("""
            <div class="branding-side">
                <img src="https://img.icons8.com/fluency/144/shield.png" width="100">
                <h1>CrimeWatch Portal</h1>
                <p style="font-size: 20px; color: #cbd5e1; line-height: 1.4;">
                    Advanced crime analytics and patrol management system for law enforcement in Chennai.
                </p>
                <br>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px; color: white; font-weight: 500;">
                    <div>🔹 Real-time Hotspot Mapping</div>
                    <div>🔹 Predictive Analytics</div>
                    <div>🔹 FIR Management</div>
                    <div>🔹 Patrol Optimization</div>
                </div>
            </div>
        """, unsafe_allow_html=True)

    with col_right:
        # Right side: Login Form
        # We wrap the login form in a standard Streamlit container for better alignment
        st.markdown("<h2 style='text-align: center; margin-top: 0; color: #1e293b;'>Welcome Back</h2>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: #64748b; margin-bottom: 25px;'>Sign in to access the command center</p>", unsafe_allow_html=True)
        
        # Using a border=True container replaces the custom 'login-wrapper' div for better Streamlit compatibility
        with st.container(border=True):
            user = st.text_input("Username", placeholder="Enter your username", key="login_user")
            pw = st.text_input("Password", type="password", placeholder="Enter your password", key="login_pw")
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            if st.button("Access Command Center ›", use_container_width=True, type="primary"):
                valid, name, role = check_login_func(user, pw)
                if valid:
                    st.session_state['authenticated'] = True
                    st.session_state['user'] = name
                    st.session_state['username'] = user
                    st.session_state['role'] = role
                    st.rerun()
                else:
                    st.error("Invalid Credentials")
            
            st.markdown("<p style='text-align: center; font-size: 11px; color: #94a3b8; margin-top: 15px;'>🔒 Secure login • All access is monitored and logged</p>", unsafe_allow_html=True)
        
        # System status footer
        st.markdown("<p style='text-align: center; color: #94a3b8; margin-top: 40px; font-size: 12px;'>● System Online • v2.4.1</p>", unsafe_allow_html=True)


# def apply_global_styles():
#     """Applies the professional Navy & Slate theme while fixing sidebar visibility."""
#     st.markdown("""
#         <style>
#             /* 1. Main Content Background */
#             .stApp { background-color: hsl(215, 25%, 97%); } 

#             /* 2. Fix the Sidebar Appearance */
#             [data-testid="stSidebar"] {
#                 background-color: hsl(215, 30%, 18%) !important;
#             }
#             /* Force sidebar text to be light and visible */
#             [data-testid="stSidebar"] * { 
#                 color: #f8fafc !important; 
#             }

#             /* 3. High-End Card Widgets (Main Content ONLY) */
#             /* We use :not([data-testid="stSidebar"]) to stop the sidebar from turning white */
#             [data-testid="stMain"] div[data-testid="stMetric"], 
#             [data-testid="stMain"] div.stVerticalBlockBorderWrapper > div { 
#                 background-color: white !important; 
#                 border-radius: 0.75rem !important; 
#                 box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1) !important;
#                 border: 1px solid #e2e8f0 !important;
#                 color: #1e293b !important;
#             }

#             /* 4. Professional Sidebar Button (Logout) */
#             [data-testid="stSidebar"] button {
#                 background-color: rgba(255, 255, 255, 0.05) !important;
#                 border: 1px solid rgba(255, 255, 255, 0.2) !important;
#                 color: #f8fafc !important;
#                 border-radius: 8px !important;
#                 transition: all 0.3s ease;
#             }
#             [data-testid="stSidebar"] button:hover {
#                 background-color: hsl(215, 85%, 45%) !important; /* Police Blue */
#                 border-color: transparent !important;
#             }

#             /* 5. PERMANENT VISIBILITY FOR "MY PAST NOTES" */
#             /* This targets the container and forces it to stay dark navy */
#             [data-testid="stSidebar"] .stExpander,
#             [data-testid="stSidebar"] [data-testid="stExpander"] {
#                 background-color: rgba(255, 255, 255, 0.05) !important;
#                 border: 1px solid rgba(255, 255, 255, 0.2) !important;
#                 border-radius: 0.75rem !important;
#                 margin-bottom: 15px !important;
#             }

#             /* FIX: Targets the header (summary) specifically to remove the white background */
#             [data-testid="stSidebar"] [data-testid="stExpander"] summary {
#                 background-color: transparent !important;
#                 color: #f8fafc !important;
#             }

#             /* FORCE HEADER TEXT VISIBILITY */
#             [data-testid="stSidebar"] [data-testid="stExpander"] summary p {
#                 color: #f8fafc !important;
#                 font-weight: 600 !important;
#                 opacity: 1 !important;
#             }

#             /* FORCE ICON VISIBILITY */
#             [data-testid="stSidebar"] [data-testid="stExpander"] summary svg {
#                 fill: #f8fafc !important;
#                 color: #f8fafc !important;
#                 opacity: 1 !important;
#             }
#             # /* PREVENT WHITE BOX INSIDE CONTENT AREA */
#             # /* This ensures that when opened, the note list doesn't turn white */
#             # [data-testid="stSidebar"] [data-testid="stExpander"] div[data-testid="stVerticalBlock"],
#             # [data-testid="stSidebar"] [data-testid="stExpander"] div.stVerticalBlockBorderWrapper > div {
#             #     background-color: transparent !important;
#             #     border: none !important;
#             #     box-shadow: none !important;
#             #     color: #f8fafc !important;
#             # }

#             /* 6. Header Typography */
#             h1, h2, h3 { 
#                 color: hsl(215, 85%, 45%) !important; 
#                 font-weight: 800 !important;
#             }
#         </style>
#     """, unsafe_allow_html=True)

def apply_global_styles():
    """Applies the professional Navy & Slate theme while fixing sidebar visibility."""
    st.markdown("""
        <style>
            /* 1. Main Content Background */
            .stApp { background-color: hsl(215, 25%, 97%); } 

            /* 2. Fix the Sidebar Appearance */
            [data-testid="stSidebar"] {
                background-color: hsl(215, 30%, 18%) !important;
            }
            /* Force sidebar text to be light and visible */
            [data-testid="stSidebar"] * { 
                color: #f8fafc !important; 
            }

            /* 3. High-End Card Widgets (Main Content ONLY) */
            /* We use :not([data-testid="stSidebar"]) to stop the sidebar from turning white */
            [data-testid="stMain"] div[data-testid="stMetric"], 
            [data-testid="stMain"] div.stVerticalBlockBorderWrapper > div { 
                background-color: white !important; 
                border-radius: 0.75rem !important; 
                box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1) !important;
                border: 1px solid #e2e8f0 !important;
                color: #1e293b !important;
            }

            /* 4. Professional Sidebar Button (Logout) */
            [data-testid="stSidebar"] button {
                background-color: rgba(255, 255, 255, 0.05) !important;
                border: 1px solid rgba(255, 255, 255, 0.2) !important;
                color: #f8fafc !important;
                border-radius: 8px !important;
                transition: all 0.3s ease;
            }
            [data-testid="stSidebar"] button:hover {
                background-color: hsl(215, 85%, 45%) !important; /* Police Blue */
                border-color: transparent !important;
            }

            /* 5. PERMANENT VISIBILITY FOR "MY PAST NOTES" */
            /* This targets the container and forces it to stay dark navy */
            [data-testid="stSidebar"] .stExpander,
            [data-testid="stSidebar"] [data-testid="stExpander"] {
                background-color: rgba(255, 255, 255, 0.05) !important;
                border: 1px solid rgba(255, 255, 255, 0.2) !important;
                border-radius: 0.75rem !important;
                margin-bottom: 15px !important;
            }

            /* FIX: Targets the header (summary) specifically to remove the white background */
            [data-testid="stSidebar"] [data-testid="stExpander"] summary {
                background-color: transparent !important;
                color: #f8fafc !important;
            }

            /* FORCE HEADER TEXT VISIBILITY */
            [data-testid="stSidebar"] [data-testid="stExpander"] summary p {
                color: #f8fafc !important;
                font-weight: 600 !important;
                opacity: 1 !important;
            }

            /* FORCE ICON VISIBILITY */
            [data-testid="stSidebar"] [data-testid="stExpander"] summary svg {
                fill: #f8fafc !important;
                color: #f8fafc !important;
                opacity: 1 !important;
            }
            /* High-End Metric Card Styling - Light Navy Theme */
            div[data-testid="stMetric"] { 
                /* Change this to a light navy tint */
                background-color: #f0f4f8 !important; 
                
                border-radius: 12px !important; 
                border: 1px solid #d1d9e6 !important;
                
                /* Keep the professional accent border on the left */
                border-left: 6px solid hsl(215, 85%, 45%) !important; 
                
                /* Large size and high padding as requested */
                padding: 20px 30px !important; 
                min-height: 50px !important; 
                
                box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1) !important;
                display: flex !important;
                flex-direction: column !important;
                justify-content: center !important;
            }

            /* Ensure text contrast is high against the light navy */
            div[data-testid="stMetricLabel"] {
                color: #334155 !important;
                font-weight: 600 !important;
            }
            div[data-testid="stMetricValue"] {
                color: #0f172a !important;
            }
            /* 6. Header Typography */
            h1, h2, h3 { 
                color: hsl(215, 85%, 45%) !important; 
                font-weight: 800 !important;
            }
        </style>
    """, unsafe_allow_html=True)

