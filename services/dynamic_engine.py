"""
Voice of Interns™ — Dynamic Dashboard Engine & Dataset Manager (V2 Enterprise)
Metadata-driven UI generation layer supporting multi-dataset filtering, dynamic schema detection,
side-by-side comparative analysis, and dataset metadata cards.
"""

import json
import logging
from typing import Dict, List, Any, Tuple, Optional
import pandas as pd
import streamlit as st
import plotly.express as px

from database.repository import get_all_datasets, get_dataset_by_id, get_active_dataset

logger = logging.getLogger("voi.services.dynamic_engine")

def safe_numeric(val: Any) -> pd.Series:
    """Safely converts a pandas Series, list, or scalar value to a numeric pandas Series.
    Handles %, whitespace, None, empty strings, 'N/A', etc., gracefully coercing non-numerics to NaN.
    """
    if val is None:
        return pd.Series(dtype=float)
    if isinstance(val, pd.Series):
        if val.empty:
            return pd.Series(dtype=float)
        cleaned = val.astype(str).str.strip().str.replace("%", "", regex=False)
        return pd.to_numeric(cleaned, errors="coerce")
    elif isinstance(val, (list, tuple)):
        s = pd.Series(val)
        cleaned = s.astype(str).str.strip().str.replace("%", "", regex=False)
        return pd.to_numeric(cleaned, errors="coerce")
    else:
        clean_str = str(val).replace("%", "").strip()
        try:
            return pd.Series([float(clean_str)])
        except (ValueError, TypeError):
            return pd.Series([float("nan")])

# ---------------------------------------------------------------------------
# 1. State Management for Multi-Dataset Selection & Comparison Mode
# ---------------------------------------------------------------------------
def get_active_dataset_ids() -> List[str]:
    """Retrieve list of active dataset IDs from session state, defaulting to ALL."""
    val = st.session_state.get("active_dataset_ids", ["ALL"])
    if isinstance(val, str):
        return [val]
    if not val:
        return ["ALL"]
    return val

def set_active_dataset_ids(dataset_ids: List[str]) -> None:
    """Set active dataset IDs in session state."""
    st.session_state["active_dataset_ids"] = dataset_ids

def set_active_dataset_id(dataset_id: str) -> None:
    """Set active dataset ID in session state (backward compatibility wrapper)."""
    set_active_dataset_ids([dataset_id])

def get_active_dataset_id() -> str:
    """Legacy helper returning primary active ID or ALL."""
    ids = get_active_dataset_ids()
    return ids[0] if ids else "ALL"

def get_comparison_mode() -> str:
    """Return current analysis mode ('Combined Analysis' or 'Comparative Analysis')."""
    return st.session_state.get("dataset_analysis_mode", "Combined Analysis")

def is_comparative_mode() -> bool:
    """Returns True if comparative analysis mode is selected across datasets."""
    return st.session_state.get("dataset_analysis_mode") == "Comparative Analysis"

def filter_df_by_dataset(df: pd.DataFrame, dataset_col: str = "dataset_id") -> pd.DataFrame:
    """Filter input DataFrame by currently active dataset IDs."""
    selected_ids = get_active_dataset_ids()
    if not selected_ids or "ALL" in selected_ids or df.empty or dataset_col not in df.columns:
        return df
    return df[df[dataset_col].isin(selected_ids)]

# ---------------------------------------------------------------------------
# 2. Dataset Selector Sidebar Widget
# ---------------------------------------------------------------------------
def render_dataset_selector_sidebar() -> None:
    """Renders the Multi-Dataset Selector and Analysis Mode toggle in sidebar."""
    st.sidebar.markdown("### 📊 Dataset Manager")
    
    all_ds = [dict(d) for d in get_all_datasets()]
    
    if not all_ds:
        st.sidebar.warning("No datasets uploaded yet.")
        set_active_dataset_ids(["ALL"])
        return

    # Map dataset_id to dataset dict
    ds_map = {d["dataset_id"]: d for d in all_ds}
    all_keys = list(ds_map.keys())
    
    options = ["ALL"] + all_keys
    
    def format_ds_label(key: str) -> str:
        if key == "ALL":
            return "🌐 All Uploaded Datasets (Combined)"
        d = ds_map.get(key, {})
        name = d.get("name", "Dataset")
        period = d.get("reporting_period", "General")
        recs = d.get("total_records", 0)
        return f"📄 {name} ({period} · {recs:,} rows)"

    current_selection = get_active_dataset_ids()
    valid_selection = [k for k in current_selection if k in options]
    if not valid_selection:
        valid_selection = ["ALL"]

    btn_col1, btn_col2 = st.sidebar.columns(2)
    with btn_col1:
        if st.button("☑ Select All", key="btn_select_all_ds"):
            set_active_dataset_ids(["ALL"])
            st.rerun()

    with btn_col2:
        if st.button("☒ Clear", key="btn_clear_ds"):
            if all_keys:
                set_active_dataset_ids([all_keys[0]])
            else:
                set_active_dataset_ids(["ALL"])
            st.rerun()

    selected_ids = st.sidebar.multiselect(
        "Select Active Datasets:",
        options=options,
        default=valid_selection,
        format_func=format_ds_label,
        help="Select one or more datasets to analyze.",
        key="sidebar_dataset_multiselect"
    )

    # Enforce mutual exclusivity: if 'ALL' selected, ignore others; ensure at least one selection
    if "ALL" in selected_ids:
        selected_ids = ["ALL"]
    elif not selected_ids:
        selected_ids = ["ALL"]
    else:
        selected_ids = [s for s in selected_ids if s != "ALL"]

    if selected_ids != current_selection:
        final_ids = selected_ids
        # Enforce exactly two datasets when Comparative Analysis mode is active
        if get_comparison_mode() == "Comparative Analysis":
            if len(final_ids) != 2:
                # Try to pick first two non-ALL datasets if available
                non_all = [s for s in final_ids if s != "ALL"]
                if len(non_all) >= 2:
                    final_ids = non_all[:2]
                else:
                    final_ids = ["ALL"]
                st.warning("Comparative Analysis requires exactly two datasets; selection adjusted.")
        set_active_dataset_ids(final_ids)
        st.rerun()

    st.sidebar.markdown("---")
    # Dataset Comparison Mode Toggle
    analysis_mode = st.sidebar.radio(
        "Analysis Mode:",
        options=["Combined Analysis", "Comparative Analysis"],
        index=0 if get_comparison_mode() == "Combined Analysis" else 1,
        help="Combined: Consolidates data. Comparative: Displays side-by-side metric trends.",
        key="sidebar_analysis_mode_radio"
    )
    if analysis_mode != st.session_state.get("dataset_analysis_mode"):
        st.session_state["dataset_analysis_mode"] = analysis_mode
        st.rerun()

# ---------------------------------------------------------------------------
# 3. Dynamic Metadata Context Cards & Banners
# ---------------------------------------------------------------------------
def render_active_dataset_banner() -> None:
    """Render metadata cards for all selected datasets."""
    selected_ids = get_active_dataset_ids()
    comp_mode = get_comparison_mode()
    
    if "ALL" in selected_ids or not selected_ids:
        all_ds = get_all_datasets()
        count = len(all_ds)
        st.info(f"🌐 **Active Context:** All Uploaded Datasets ({count} registered datasets) | Mode: **{comp_mode}**")
        return

    all_ds = [dict(d) for d in get_all_datasets()]
    ds_map = {d["dataset_id"]: d for d in all_ds}
    
    selected_dicts = [ds_map[sid] for sid in selected_ids if sid in ds_map]
    if not selected_dicts:
        return

    st.markdown(f"#### 📄 Active Dataset Context ({len(selected_dicts)} Selected · Mode: **{comp_mode}**)")
    cols = st.columns(min(len(selected_dicts), 4))
    
    for idx, ds in enumerate(selected_dicts):
        dqs = ds.get('data_quality_score', 100.0)
        badge_cls = "status-ok" if dqs >= 85 else ("status-warn" if dqs >= 70 else "status-err")
        period = ds.get('reporting_period', 'General')
        version = ds.get('questionnaire_version', 'v1.0')
        recs = ds.get('total_records', 0)
        filename = ds.get('filename', 'N/A')
        name = ds.get('name', filename)
        upload_dt = str(ds.get('upload_date', ''))[:10]
        
        with cols[idx % 4]:
            st.markdown(
                f"""
                <div style="background:linear-gradient(135deg, #1e293b 0%, #0f172a 100%);padding:0.85rem;border-radius:8px;color:#f8fafc;margin-bottom:1rem;">
                    <div style="font-weight:700;font-size:0.95rem;color:#38bdf8;">📄 {name}</div>
                    <div style="color:#94a3b8;font-size:0.78rem;margin-top:0.3rem;">
                        File: <b>{filename}</b><br/>
                        Version: <b>{version}</b> | Period: <b>{period}</b><br/>
                        Records: <b>{recs:,}</b> | Uploaded: <b>{upload_dt}</b>
                    </div>
                    <div style="margin-top:0.4rem;">
                        <span class="status-badge {badge_cls}">DQS: {dqs:.1f}%</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

# ---------------------------------------------------------------------------
# 4. On-the-Fly Dynamic Column Classification
# ---------------------------------------------------------------------------
def detect_column_types(df: pd.DataFrame) -> Dict[str, List[str]]:
    """Inspects dataframe columns and classifies them on-the-fly."""
    types = {
        "rating_cols": [],
        "text_cols": [],
        "boolean_cols": [],
        "categorical_cols": [],
        "numeric_cols": [],
        "dynamic_cols": []
    }
    
    if df.empty:
        return types
        
    standard_core = {
        "id", "feedback_id", "raw_feedback_id", "dataset_id", "timestamp", "intern_name",
        "intern_id", "email", "college", "batch", "session_name", "trainer_name", "session_date",
        "created_at", "updated_at", "imported_at", "processed_at", "processing_status",
        "validation_status", "processing_version", "is_duplicate", "combined_feedback_clean"
    }
    
    for col in df.columns:
        if col in standard_core or col.endswith("_clean"):
            continue
            
        s = df[col].dropna()
        if s.empty:
            continue
            
        # Rating Columns
        if "rating" in col.lower() or "score" in col.lower() or "experience" in col.lower():
            types["rating_cols"].append(col)
            if col not in {"trainer_rating", "session_rating", "practical_examples_rating", "communication_rating", "doubt_clarification_rating", "overall_satisfaction_rating"}:
                types["dynamic_cols"].append(col)
            continue
            
        # Boolean Columns
        if col in {"session_understandable", "attend_same_trainer_again", "would_attend_again", "ppo_interest"}:
            types["boolean_cols"].append(col)
            continue
            
        # Text Columns
        if col in {"liked_most", "improvement_feedback", "suggestions_text", "topics_to_learn", "post_internship_requests", "future_learning_interest", "requested_skills"}:
            types["text_cols"].append(col)
            continue
            
        # Categorical / Meta
        if s.dtype == 'object' or s.nunique() < 30:
            types["categorical_cols"].append(col)
        elif pd.api.types.is_numeric_dtype(s):
            types["numeric_cols"].append(col)
            
    return types

def render_dynamic_rating_cards(df: pd.DataFrame) -> None:
    """Render dynamic rating cards for any custom ratings present in active dataset."""
    col_types = detect_column_types(df)
    dyn_ratings = col_types["dynamic_cols"]
    
    if not dyn_ratings:
        return
        
    st.markdown("### 🌟 Dynamic Metrics (Auto-Detected)")
    cols = st.columns(min(len(dyn_ratings), 5))
    
    for i, col in enumerate(dyn_ratings[:5]):
        val = safe_numeric(df[col]).dropna()
        if not val.empty:
            mean_val = float(val.mean())
            disp_name = col.replace("_rating", "").replace("_", " ").title()
            with cols[i % 5]:
                st.markdown(
                    f"""
                    <div class='kpi-card' style='border-top:3px solid #0284c7;'>
                        <div class='kpi-value'>{mean_val:.2f} ★</div>
                        <div class='kpi-label'>{disp_name}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

def parse_dynamic_json_attributes(df: pd.DataFrame) -> pd.DataFrame:
    """Expands `dynamic_attributes` JSON field into top-level columns if present."""
    if df.empty or "dynamic_attributes" not in df.columns:
        return df
        
    df_copy = df.copy()
    json_rows = []
    
    for _, row in df_copy.iterrows():
        dyn_str = row.get("dynamic_attributes")
        attr_dict = {}
        if dyn_str and isinstance(dyn_str, str) and dyn_str.startswith("{"):
            try:
                attr_dict = json.loads(dyn_str)
            except Exception:
                pass
        json_rows.append(attr_dict)
        
    attr_df = pd.DataFrame(json_rows, index=df_copy.index)
    for col in attr_df.columns:
        if col not in df_copy.columns:
            df_copy[col] = attr_df[col]
            
    return df_copy

# ---------------------------------------------------------------------------
# 5. Side-by-Side Comparative Analysis Engine
# ---------------------------------------------------------------------------
def render_comparative_analysis_view(all_df: pd.DataFrame) -> None:
    """Renders side-by-side comparative analysis dashboard comparing active datasets independently."""
    st.markdown("## ⚔️ Comparative Analysis Dashboard (Dataset A vs Dataset B)")
    st.caption("Independent side-by-side dataset comparison with rating deltas, trainer breakdown, and dynamic metric comparisons.")

    all_ds = [dict(d) for d in get_all_datasets()]
    if len(all_ds) < 2:
        st.warning("Comparative Analysis requires at least 2 uploaded datasets. Upload additional CSVs to compare.")
        return

    active_ids = get_active_dataset_ids()
    if "ALL" in active_ids or len(active_ids) == 0:
        cmp_datasets = all_ds
    else:
        ds_map = {d["dataset_id"]: d for d in all_ds}
        cmp_datasets = [ds_map[sid] for sid in active_ids if sid in ds_map]

    if len(cmp_datasets) < 2:
        cmp_datasets = all_ds[:2]

    # Compute metrics for each dataset independently using safe_numeric
    dataset_metrics = []
    for ds in cmp_datasets:
        did = ds["dataset_id"]
        sub_df = all_df[all_df["dataset_id"] == did] if "dataset_id" in all_df.columns else pd.DataFrame()
        
        cnt = len(sub_df)
        avg_sess = float(safe_numeric(sub_df["session_rating"]).mean()) if not sub_df.empty and "session_rating" in sub_df.columns else 0.0
        avg_trn = float(safe_numeric(sub_df["trainer_rating"]).mean()) if not sub_df.empty and "trainer_rating" in sub_df.columns else 0.0
        avg_sat = float(safe_numeric(sub_df["overall_satisfaction_rating"]).mean()) if not sub_df.empty and "overall_satisfaction_rating" in sub_df.columns else 0.0
        avg_att = float(safe_numeric(sub_df["attendance_percentage"]).mean()) if not sub_df.empty and "attendance_percentage" in sub_df.columns else 0.0

        dataset_metrics.append({
            "dataset_id": did,
            "name": ds.get("name", ds.get("filename", did)),
            "version": ds.get("questionnaire_version", "v1.0"),
            "period": ds.get("reporting_period", "N/A"),
            "records": cnt,
            "avg_sess": avg_sess,
            "avg_trn": avg_trn,
            "avg_sat": avg_sat,
            "avg_att": avg_att,
            "df": sub_df,
        })

    # Render Side-by-Side KPI Cards for Datasets
    cols = st.columns(len(dataset_metrics))
    for idx, m in enumerate(dataset_metrics):
        with cols[idx]:
            st.markdown(
                f"""
                <div style="background:linear-gradient(135deg, #1e293b 0%, #0f172a 100%);padding:1rem;border-radius:10px;color:#f8fafc;margin-bottom:1rem;border-top:4px solid #38bdf8;">
                    <div style="font-weight:700;font-size:1.1rem;color:#38bdf8;">📄 {m['name']}</div>
                    <div style="color:#94a3b8;font-size:0.8rem;margin-bottom:0.5rem;">Version: {m['version']} | Period: {m['period']}</div>
                    <div style="font-size:1.4rem;font-weight:700;margin-top:0.4rem;">{m['records']:,} Records</div>
                    <hr style="border-color:#334155;margin:0.5rem 0;"/>
                    <div style="font-size:0.9rem;">⭐ Session Rating: <b>{m['avg_sess']:.2f}</b></div>
                    <div style="font-size:0.9rem;">👨‍🏫 Trainer Rating: <b>{m['avg_trn']:.2f}</b></div>
                    <div style="font-size:0.9rem;">😊 CSAT Score: <b>{m['avg_sat']:.2f}</b></div>
                    <div style="font-size:0.9rem;">📅 Attendance: <b>{m['avg_att']:.1f}%</b></div>
                </div>
                """,
                unsafe_allow_html=True
            )

    # Compute Deltas if exactly 2 or more datasets
    if len(dataset_metrics) >= 2:
        dsA, dsB = dataset_metrics[0], dataset_metrics[1]
        sess_diff = dsB["avg_sess"] - dsA["avg_sess"]
        trn_diff = dsB["avg_trn"] - dsA["avg_trn"]
        sat_diff = dsB["avg_sat"] - dsA["avg_sat"]
        att_diff = dsB["avg_att"] - dsA["avg_att"]

        def fmt_delta(val, suffix=""):
            sign = "+" if val >= 0 else ""
            color = "#22c55e" if val >= 0 else "#ef4444"
            return f"<span style='color:{color};font-weight:700;'>{sign}{val:.2f}{suffix}</span>"

        st.markdown(
            f"""
            <div style="background:#0f172a;border:1px solid #334155;padding:1rem;border-radius:10px;margin-bottom:1.5rem;text-align:center;">
                <h4 style="color:#f8fafc;margin-bottom:0.5rem;">📊 Metric Delta ({dsB['name']} vs {dsA['name']})</h4>
                <div style="display:flex;justify-content:space-around;font-size:1rem;color:#e2e8f0;">
                    <div>Session Rating Delta: {fmt_delta(sess_diff)}</div>
                    <div>Trainer Rating Delta: {fmt_delta(trn_diff)}</div>
                    <div>CSAT Delta: {fmt_delta(sat_diff)}</div>
                    <div>Attendance Delta: {fmt_delta(att_diff, '%')}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    # Comparison Bar Chart
    cmp_chart_df = pd.DataFrame([{
        "Dataset": m["name"],
        "Session Rating": m["avg_sess"],
        "Trainer Rating": m["avg_trn"],
        "CSAT Rating": m["avg_sat"],
    } for m in dataset_metrics])

    fig_cmp = px.bar(
        cmp_chart_df,
        x="Dataset",
        y=["Session Rating", "Trainer Rating", "CSAT Rating"],
        barmode="group",
        title="Side-by-Side Performance Metric Comparison",
        color_discrete_sequence=["#38bdf8", "#818cf8", "#34d399"]
    )
    st.plotly_chart(fig_cmp, use_container_width=True)
