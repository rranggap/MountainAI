import streamlit as st

st.set_page_config(
    page_title="MountainAI",
    page_icon=":material/terrain:",
    layout="wide",
)

st.logo(
    "https://img.icons8.com/fluency/96/mountain.png",
    size="large",
)

pg = st.navigation(
    {
        "Overview": [
            st.Page("app_pages/dashboard.py", title="Dashboard", icon=":material/dashboard:"),
        ],
        "AI Tools": [
            st.Page("app_pages/video_analyzer.py", title="Video analyzer", icon=":material/movie_filter:"),
            st.Page("app_pages/video_editor.py", title="Video editor", icon=":material/video_settings:"),
            st.Page("app_pages/content_planner.py", title="Content planner", icon=":material/edit_note:"),
            st.Page("app_pages/transcribe.py", title="Transcribe", icon=":material/subtitles:"),
            st.Page("app_pages/mountain_guide.py", title="Mountain guide", icon=":material/explore:"),
        ],
        "Research": [
            st.Page("app_pages/trend_hunter.py", title="Trend hunter", icon=":material/trending_up:"),
        ],
        "Data": [
            st.Page("app_pages/history.py", title="History", icon=":material/history:"),
            st.Page("app_pages/projects.py", title="Projects", icon=":material/folder:"),
        ],
    }
)

pg.run()