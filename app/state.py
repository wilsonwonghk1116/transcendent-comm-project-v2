"""
Application state management with caching and polling
"""
import time
import os
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
import streamlit as st


@dataclass
class AppState:
    """Global application state with caching"""
    cached_debates: Dict[str, Any] = field(default_factory=dict)
    cached_questions: List[Dict[str, Any]] = field(default_factory=list)
    cached_evolution_stats: Dict[str, Any] = field(default_factory=dict)
    file_mtimes: Dict[str, float] = field(default_factory=dict)
    last_poll_time: float = 0.0
    polling_interval: float = 5.0  # seconds
    
    def should_refresh_file(self, filepath: str) -> bool:
        """Check if file needs refresh based on mtime"""
        if not os.path.exists(filepath):
            return False
        
        current_mtime = os.path.getmtime(filepath)
        last_mtime = self.file_mtimes.get(filepath, 0)
        
        if current_mtime > last_mtime:
            self.file_mtimes[filepath] = current_mtime
            return True
        return False
    
    def should_poll(self) -> bool:
        """Check if it's time to poll for updates"""
        current_time = time.time()
        if current_time - self.last_poll_time > self.polling_interval:
            self.last_poll_time = current_time
            return True
        return False


def get_app_state() -> AppState:
    """Get or create app state in Streamlit session"""
    if 'app_state' not in st.session_state:
        st.session_state.app_state = AppState()
    return st.session_state.app_state


def update_polling_interval(interval: float):
    """Update polling interval"""
    state = get_app_state()
    state.polling_interval = interval


def clear_cache():
    """Clear all cached data"""
    state = get_app_state()
    state.cached_debates.clear()
    state.cached_questions.clear()
    state.cached_evolution_stats.clear()
    state.file_mtimes.clear()
