# Weeks 21-22: Monitoring & Observability

> **Goal:** Know when your system is failing before your users tell you. Build dashboards that track model performance, query quality, latency, and cost — and alerts that fire automatically.

**Budget:** 2 weeks, 20-25 hours total.

---

## The Monitoring Mental Model

```
Without monitoring (what you have now):
  User: "The answers have been wrong for 3 days!"
  You: "What? Let me check... I have no idea what happened."

With monitoring (what you're building):
  Alert at 2am: "Avg confidence dropped from 81% → 45% in last hour"
  You: Check dashboard → new docs added with different format → re-index
  Total downtime: 1 hour instead of 3 days
```

**The three types of things to monitor:**

| Type | What it is | Example alert |
|------|------------|---------------|
| System health | Is the service running? | API returns 503 |
| Model quality | Are answers good? | Avg confidence < 50% |
| Business metrics | Are users happy? | Helpful feedback < 40% |

---

## Week 21, Day 1-3 - Performance Dashboard

### Project 21.1: Real-Time Monitoring Dashboard

**What it does:** A Streamlit dashboard showing live metrics for your production system.

**Install:**
```bash
pip install plotly pandas
```

**File: `projects/week-21/monitoring_dashboard.py`**

```python
"""
Monitoring Dashboard for Doc Q&A System
Shows: query volume, latency, confidence, cost, error rate
Auto-refreshes every 30 seconds.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

st.set_page_config(page_title="AI System Monitor", layout="wide", page_icon="📊")

# Point to your existing analytics DB
DB_PATH = Path("../week-03/doc_qa_system/data/analytics.db")

def load_data(hours: int = 24) -> pd.DataFrame:
    """Load recent query data from SQLite."""
    if not DB_PATH.exists():
        return pd.DataFrame()
    cutoff = (datetime.now() - timedelta(hours=hours)).isoformat()
    with sqlite3.connect(str(DB_PATH)) as conn:
        df = pd.read_sql_query(
            "SELECT * FROM queries WHERE timestamp > ? ORDER BY timestamp DESC",
            conn, params=(cutoff,)
        )
    if not df.empty:
        df["timestamp"] = pd.to_datetime(df["timestamp"])
    return df

def load_feedback() -> pd.DataFrame:
    if not DB_PATH.exists():
        return pd.DataFrame()
    with sqlite3.connect(str(DB_PATH)) as conn:
        return pd.read_sql_query("SELECT * FROM feedback ORDER BY timestamp DESC", conn)

# ── Dashboard ─────────────────────────────────────────────────────
st.title("AI System Monitor")

# Auto-refresh
refresh_interval = st.sidebar.slider("Auto-refresh (sec)", 10, 300, 60)
st.sidebar.caption(f"Last updated: {datetime.now().strftime('%H:%M:%S')}")

time_window = st.sidebar.selectbox("Time window", [1, 6, 24, 48, 168], index=2, format_func=lambda h: f"Last {h}h")
st.experimental_rerun() if st.button("Refresh Now") else None

df = load_data(time_window)
feedback_df = load_feedback()

if df.empty:
    st.warning("No data yet. Run some queries through your Doc Q&A system first.")
    st.stop()

# ── Summary metrics ───────────────────────────────────────────────
c1, c2, c3, c4, c5 = st.columns(5)

with c1:
    st.metric("Total Queries", len(df))
with c2:
    avg_latency = df["response_time"].mean()
    st.metric("Avg Latency", f"{avg_latency:.2f}s", delta=f"{avg_latency - df['response_time'].median():.2f}s vs median")
with c3:
    avg_conf = df["confidence"].mean()
    color = "normal" if avg_conf > 0.6 else "inverse"
    st.metric("Avg Confidence", f"{avg_conf:.0%}", delta_color=color)
with c4:
    total_tokens = df["tokens_used"].sum() if "tokens_used" in df else 0
    st.metric("Tokens Used", f"{total_tokens:,}")
with c5:
    cost = (total_tokens / 1_000_000) * 1.00
    st.metric("Est. Cost", f"${cost:.4f}")

# ── Alert banner ──────────────────────────────────────────────────
alerts = []
if avg_conf < 0.5:
    alerts.append(f"Low confidence: {avg_conf:.0%} (threshold: 50%)")
if avg_latency > 5.0:
    alerts.append(f"Slow responses: avg {avg_latency:.1f}s (threshold: 5s)")

recent_errors = len(df[df["response_time"] > 10]) if not df.empty else 0
if recent_errors > 0:
    alerts.append(f"{recent_errors} very slow responses (>10s)")

if alerts:
    st.error("ALERTS:\n" + "\n".join(f"• {a}" for a in alerts))
else:
    st.success("All metrics healthy")

# ── Charts ────────────────────────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.subheader("Query Volume Over Time")
    if len(df) > 1:
        df_hourly = df.set_index("timestamp").resample("1h").size().reset_index(name="count")
        fig = px.bar(df_hourly, x="timestamp", y="count", title="Queries per Hour")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Not enough data for time series")

with col2:
    st.subheader("Confidence Distribution")
    fig = px.histogram(df, x="confidence", nbins=20, range_x=[0, 1],
                       title="Distribution of Confidence Scores",
                       color_discrete_sequence=["#4299e1"])
    fig.add_vline(x=0.7, line_dash="dash", line_color="green", annotation_text="Good (70%)")
    fig.add_vline(x=0.4, line_dash="dash", line_color="orange", annotation_text="Warn (40%)")
    st.plotly_chart(fig, use_container_width=True)

col3, col4 = st.columns(2)

with col3:
    st.subheader("Response Time Distribution")
    fig = px.box(df, y="response_time", title="Response Time (seconds)")
    st.plotly_chart(fig, use_container_width=True)

with col4:
    if not feedback_df.empty:
        st.subheader("User Feedback")
        counts = feedback_df["rating"].value_counts().reset_index()
        counts.columns = ["rating", "count"]
        colors = {"helpful": "#68d391", "neutral": "#f6e05e", "unhelpful": "#fc8181"}
        counts["color"] = counts["rating"].map(colors)
        fig = px.pie(counts, values="count", names="rating", title="Feedback Breakdown",
                     color_discrete_map=colors)
        st.plotly_chart(fig, use_container_width=True)

# ── Recent queries table ──────────────────────────────────────────
st.subheader("Recent Queries")
display_cols = ["timestamp", "query", "response_time", "confidence"]
available = [c for c in display_cols if c in df.columns]
st.dataframe(df[available].head(20), use_container_width=True)

# Auto-refresh via Streamlit
import time
time.sleep(refresh_interval)
st.rerun()
```

**Run it:**
```bash
python -m streamlit run week-21/monitoring_dashboard.py
```

---

## Week 21, Day 4-7 - Alerting System

### Project 21.2: Automated Alerts

**What it does:** Check metrics every N minutes and send Slack message (or print to log) when thresholds are breached.

**File: `projects/week-21/alert_monitor.py`**

```python
"""
Automated alert monitor.
Checks metrics periodically and fires alerts on threshold breaches.
Run as a background process: python alert_monitor.py
"""
import sys, os, time, sqlite3, json, smtplib
from datetime import datetime, timedelta
from pathlib import Path

DB_PATH = Path("../week-03/doc_qa_system/data/analytics.db")

# Alert thresholds
THRESHOLDS = {
    "min_confidence": 0.50,      # alert if avg confidence drops below this
    "max_avg_latency_s": 5.0,    # alert if avg response time exceeds this
    "max_error_rate": 0.10,      # alert if >10% queries fail (very slow = proxy for failure)
    "min_queries_per_hour": 0,   # alert if no queries (service might be down)
}

def get_recent_metrics(minutes: int = 60) -> dict:
    """Get metrics from last N minutes."""
    if not DB_PATH.exists():
        return {}
    cutoff = (datetime.now() - timedelta(minutes=minutes)).isoformat()
    with sqlite3.connect(str(DB_PATH)) as conn:
        row = conn.execute("""
            SELECT COUNT(*), AVG(confidence), AVG(response_time),
                   SUM(tokens_used), MAX(response_time)
            FROM queries WHERE timestamp > ?
        """, (cutoff,)).fetchone()

    n, avg_conf, avg_rt, total_tok, max_rt = row
    return {
        "query_count": n or 0,
        "avg_confidence": avg_conf or 0,
        "avg_response_time": avg_rt or 0,
        "total_tokens": total_tok or 0,
        "max_response_time": max_rt or 0,
        "error_proxy": len([1 for _ in range(n or 0) if (max_rt or 0) > 15]),  # rough
        "window_minutes": minutes,
    }

def check_alerts(metrics: dict) -> list[str]:
    """Return list of alert messages (empty = all good)."""
    alerts = []
    m = metrics

    if m.get("avg_confidence", 1) < THRESHOLDS["min_confidence"] and m.get("query_count", 0) > 5:
        alerts.append(f"LOW CONFIDENCE: {m['avg_confidence']:.0%} (threshold: {THRESHOLDS['min_confidence']:.0%})")

    if m.get("avg_response_time", 0) > THRESHOLDS["max_avg_latency_s"]:
        alerts.append(f"HIGH LATENCY: avg {m['avg_response_time']:.1f}s (threshold: {THRESHOLDS['max_avg_latency_s']}s)")

    return alerts

def send_alert(message: str, channel: str = "log"):
    """Send alert. channel='log' prints to console. channel='slack' posts to Slack webhook."""
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    formatted = f"[ALERT {ts}] {message}"

    if channel == "log":
        print(formatted)

    elif channel == "slack":
        webhook_url = os.getenv("SLACK_WEBHOOK_URL", "")
        if not webhook_url:
            print(f"[No Slack webhook configured] {formatted}")
            return
        import httpx
        httpx.post(webhook_url, json={"text": formatted})

    # Always log to file
    with open("alerts.log", "a") as f:
        f.write(formatted + "\n")

def run_monitor(check_interval_seconds: int = 300, alert_channel: str = "log"):
    """Main monitoring loop."""
    print(f"Alert monitor started. Checking every {check_interval_seconds}s...")
    _alerted: set[str] = set()  # Track active alerts to avoid spam

    while True:
        metrics = get_recent_metrics(minutes=60)
        alerts = check_alerts(metrics)

        for alert in alerts:
            if alert not in _alerted:
                send_alert(alert, channel=alert_channel)
                _alerted.add(alert)

        # Clear resolved alerts
        _alerted = {a for a in _alerted if a in alerts}

        if not alerts:
            print(f"[{datetime.now().strftime('%H:%M')}] OK — {metrics.get('query_count', 0)} queries, "
                  f"conf={metrics.get('avg_confidence', 0):.0%}, "
                  f"latency={metrics.get('avg_response_time', 0):.1f}s")

        time.sleep(check_interval_seconds)

if __name__ == "__main__":
    # For testing, check every 30 seconds
    run_monitor(check_interval_seconds=30, alert_channel="log")
```

---

## Week 22 - Data Drift Detection

### Project 22.1: Query Pattern Drift Detector

**What it does:** Compares the distribution of recent queries vs historical queries. If they're very different, the user base has changed — your RAG system may need new docs.

**File: `projects/week-22/drift_detector.py`**

```python
"""
Detect if query patterns have drifted significantly.
Method: compare embedding centroid of recent queries vs historical baseline.
If cosine similarity < threshold, alert.
"""
import sys, os, sqlite3
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
from sentence_transformers import SentenceTransformer

MODEL = SentenceTransformer("BAAI/bge-small-en-v1.5")
DB_PATH = Path("../week-03/doc_qa_system/data/analytics.db")

def get_queries(days_ago_start: int, days_ago_end: int) -> list[str]:
    """Get queries from a time range."""
    if not DB_PATH.exists():
        return []
    start = (datetime.now() - timedelta(days=days_ago_start)).isoformat()
    end = (datetime.now() - timedelta(days=days_ago_end)).isoformat()
    with sqlite3.connect(str(DB_PATH)) as conn:
        rows = conn.execute(
            "SELECT query FROM queries WHERE timestamp BETWEEN ? AND ? LIMIT 200",
            (end, start)
        ).fetchall()
    return [r[0] for r in rows]

def compute_centroid(texts: list[str]) -> np.ndarray:
    """Compute mean embedding of a list of texts."""
    if not texts:
        return np.zeros(384)
    embeddings = MODEL.encode(texts)
    return embeddings.mean(axis=0)

def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-10))

def detect_drift(baseline_queries: list[str], recent_queries: list[str], threshold: float = 0.85) -> dict:
    """
    Compare baseline vs recent query patterns.
    Returns drift report.
    """
    if not baseline_queries or not recent_queries:
        return {"status": "insufficient_data", "similarity": None, "drifted": False}

    baseline_centroid = compute_centroid(baseline_queries)
    recent_centroid = compute_centroid(recent_queries)
    sim = cosine_similarity(baseline_centroid, recent_centroid)

    return {
        "status": "ok",
        "similarity": round(sim, 4),
        "drifted": sim < threshold,
        "baseline_count": len(baseline_queries),
        "recent_count": len(recent_queries),
        "interpretation": (
            "DRIFT DETECTED: Users are asking about different topics than before. "
            "Consider updating your documentation." if sim < threshold
            else "No significant drift detected."
        )
    }

if __name__ == "__main__":
    baseline = get_queries(days_ago_start=30, days_ago_end=7)
    recent = get_queries(days_ago_start=7, days_ago_end=0)

    if not baseline or not recent:
        # Generate synthetic example
        baseline = ["What is revenue recognition?", "How does the pipeline work?"] * 10
        recent = ["How do I set up SSO?", "What's the pricing?"] * 10
        print("(Using synthetic data — run real queries first)")

    report = detect_drift(baseline, recent)
    print(f"\nDrift Report:")
    print(f"  Baseline queries: {report['baseline_count']}")
    print(f"  Recent queries:   {report['recent_count']}")
    print(f"  Similarity:       {report.get('similarity', 'N/A')}")
    print(f"  Drifted:          {report['drifted']}")
    print(f"  Interpretation:   {report['interpretation']}")
```

---

## Weeks 21-22 Complete Checklist

- [ ] Built monitoring dashboard with 4+ charts
- [ ] Dashboard shows: volume, confidence, latency, feedback
- [ ] Alert system running and tested
- [ ] At least 2 alert thresholds configured
- [ ] Triggered an alert intentionally (to verify it works)
- [ ] Built drift detector
- [ ] Connected alert monitor to alert_monitor.py (runs as background process)
- [ ] Pushed all code to GitHub

### Your projects folder:
```
projects/week-21/
├── monitoring_dashboard.py
└── alert_monitor.py

projects/week-22/
└── drift_detector.py
```

---

## What's Next?

**Week 23-24:** Production best practices — circuit breakers, caching, graceful degradation, and the Level 3 capstone where you take your best project and make it production-grade.
