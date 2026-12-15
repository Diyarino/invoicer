"""Streamlit entry point: login, navigation and page routing."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from invoicer import auth, ui, views
from invoicer.config import load_settings
from invoicer.storage import Storage

ICON_FILE = Path(__file__).parent / "invoicer" / "assets" / "favicon.png"

# label -> (Material icon, page function)
PAGES = {
    "Dashboard": ("space_dashboard", views.dashboard),
    "Browse": ("receipt_long", views.browse),
    "Rechnung erstellen": ("edit_document", views.create),
    "Kunden": ("groups", views.customers_page),
    "Einstellungen": ("tune", views.settings_page),
}


@st.cache_resource
def get_storage() -> Storage:
    """Create the shared storage backend once per process."""
    return Storage(load_settings().s3)


def main() -> None:
    """Run the application."""
    st.set_page_config(
        page_title="Invoicer · NoMoreManual",
        page_icon=str(ICON_FILE) if ICON_FILE.exists() else "🧾",
        layout="wide",
    )
    ui.inject_css()
    ui.install_runtime()
    settings = load_settings()
    if not auth.is_authenticated(settings.auth):
        auth.login_screen(settings.auth)
        st.stop()
    if "nav_request" in st.session_state:
        st.session_state["nav"] = st.session_state.pop("nav_request")
    if "flash" in st.session_state:
        st.toast(st.session_state.pop("flash"), icon="✅")
    storage = get_storage()
    with st.sidebar:
        ui.sidebar_brand()
        page = st.radio(
            "Navigation", list(PAGES), key="nav", label_visibility="collapsed",
            format_func=lambda p: f":material/{PAGES[p][0]}:  {p}",
        )  # fmt: skip
        ui.sidebar_status(storage.load_index(), storage.backend)
        if st.button("Abmelden", width="stretch", icon=":material/logout:"):
            auth.logout()
            st.rerun()
    PAGES[page][1](storage, storage.load_profile())
    ui.footer()


main()
