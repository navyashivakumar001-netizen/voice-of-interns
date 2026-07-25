"""
Voice of Interns™ — Dataset Management Service
Manages global dataset selection state, query filtering, and dataset metadata.
"""
import sqlite3
import pandas as pd
import streamlit as st
from typing import Optional, List, Dict, Any, Tuple

from database.db import get_connection
from database.repository import get_all_datasets, get_active_dataset, set_active_dataset

ACTIVE_DATASET_KEY = "selected_dataset_id"

def get_current_dataset_id() -> str:
    """Return the currently selected dataset ID from session state or default active dataset."""
    if ACTIVE_DATASET_KEY in st.session_state and st.session_state[ACTIVE_DATASET_KEY]:
        return st.session_state[ACTIVE_DATASET_KEY]
    
    active_row = get_active_dataset()
    if active_row:
        ds_id = active_row["dataset_id"]
        st.session_state[ACTIVE_DATASET_KEY] = ds_id
        return ds_id
    
    return "ALL"

def render_global_dataset_selector() -> str:
    """Render Global Dataset Selector in Streamlit sidebar and return selected dataset_id."""
    datasets = [dict(d) for d in get_all_datasets(include_archived=False)]
    
    options_map: Dict[str, str] = {"ALL": "🌐 All Datasets (Combined)"}
    for ds in datasets:
        period = ds.get('reporting_period', 'General')
        label = f"📁 {ds.get('name', 'Dataset')} ({period})"
        options_map[ds["dataset_id"]] = label

    current_id = get_current_dataset_id()
    
    # Calculate index
    keys = list(options_map.keys())
    selected_idx = keys.index(current_id) if current_id in keys else 0

    st.sidebar.markdown("### 📊 Active Dataset Context")
    selected_key = st.sidebar.selectbox(
        "Select Active Dataset:",
        options=keys,
        format_func=lambda k: options_map[k],
        index=selected_idx,
        key="global_dataset_selector_dropdown"
    )

    if selected_key != st.session_state.get(ACTIVE_DATASET_KEY):
        st.session_state[ACTIVE_DATASET_KEY] = selected_key
        if selected_key != "ALL":
            set_active_dataset(selected_key)
        st.rerun()

    return selected_key

def build_dataset_filter_clause(dataset_id: str, prefix: str = "WHERE") -> Tuple[str, tuple]:
    """Build SQL WHERE or AND clause to filter by dataset_id."""
    if not dataset_id or dataset_id == "ALL":
        return "", ()
    return f" {prefix} dataset_id = ?", (dataset_id,)

def load_filtered_dataframe(query: str, dataset_id: Optional[str] = None, params: tuple = ()) -> pd.DataFrame:
    """Utility to execute query with dataset filtering."""
    if dataset_id is None:
        dataset_id = get_current_dataset_id()
    
    final_query = query
    final_params = list(params)
    
    if dataset_id and dataset_id != "ALL":
        if "WHERE" in query.upper():
            final_query = query.replace("WHERE", "WHERE dataset_id = ? AND ", 1)
        elif "GROUP BY" in query.upper():
            parts = query.upper().split("GROUP BY")
            final_query = f"{query[:len(parts[0])]} WHERE dataset_id = ? GROUP BY {parts[1]}"
        else:
            final_query = f"{query} WHERE dataset_id = ?"
        final_params.insert(0, dataset_id)
        
    with get_connection() as conn:
        return pd.read_sql_query(final_query, conn, params=tuple(final_params))
