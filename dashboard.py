import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import RequestLog

st.set_page_config(page_title="TraceAI Dashboard", layout="wide")
st.title("🚀 TraceAI - AI Observability Platform (Free Version)")

# Connect to database
engine = create_engine("sqlite:///./traceai.db")
Session = sessionmaker(bind=engine)
db = Session()

# Get all logs
logs = db.query(RequestLog).all()

if logs:
    data = []
    for log in logs:
        data.append({
            "ID": log.id,
            "Time": log.timestamp,
            "Input": (log.user_input[:80] + "...") if log.user_input and len(log.user_input) > 80 else (log.user_input or ""),
            "Prompt Version": log.prompt_version,
            "Latency (ms)": round(log.latency_ms or 0, 2),
            "Quality": log.quality_rating or "N/A",
            "Success": log.success
        })
    
    df = pd.DataFrame(data)
    
    # Metrics Cards
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Requests", len(df))
    col2.metric("Avg Latency", f"{df['Latency (ms)'].mean():.1f} ms" if not df.empty else "0 ms")
    success_rate = (df['Success'].mean() * 100) if not df.empty else 0
    col3.metric("Success Rate", f"{success_rate:.1f}%")
    
    # Best Prompt
    if not df.empty:
        prompt_perf = df.groupby("Prompt Version")["Quality"].value_counts().unstack().fillna(0)
        best_prompt = prompt_perf.idxmax().idxmax() if not prompt_perf.empty else "None"
    else:
        best_prompt = "None"
    col4.metric("Best Prompt", best_prompt)
    
    st.subheader("Quality Distribution")
    st.bar_chart(df["Quality"].value_counts())
    
    st.subheader("Prompt Performance Comparison")
    prompt_stats = df.groupby("Prompt Version").agg({
        "ID": "count",
        "Latency (ms)": "mean",
        "Quality": lambda x: round((x == "Good").mean() * 100, 1)
    }).rename(columns={"ID": "Requests", "Quality": "Good %"})
    st.dataframe(prompt_stats)
    
    st.subheader("All Request Logs")
    st.dataframe(df, use_container_width=True)

else:
    st.info("👋 No data yet! Generate some AI requests using the backend first.")
    st.write("Go to http://localhost:8000/docs to test the API")

st.caption("TraceAI - AI Pipeline Debugger & Observability Platform | Matches your mini project presentation")