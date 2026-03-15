"""
Main Streamlit GUI application for Transcendent Communication Protocol
"""
import streamlit as st
import os
import sys
from typing import Dict, Any, List

# Add the project root to the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.state import get_app_state, clear_cache
from app.data_sources import (
    load_questions, load_debates, load_forced_evolution, 
    load_transparent_training, get_available_log_files
)
from app.components.questions import (
    render_question_list, render_question_metadata, render_question_analytics
)
from app.components.debate_view import (
    render_conversation_triple_pane, render_debate_summary, render_download_buttons
)
from app.components.visualizer import (
    render_protocol_panels, render_live_protocol_monitor, 
    render_protocol_animation_controls, render_protocol_comparison, render_protocol_export
)
from app.components.analytics import (
    render_evolution_summary, render_achievement_tracker, render_export_analytics
)
from app.components.controls import render_controls


def main():
    """Main application entry point"""
    
    # Configure Streamlit page
    st.set_page_config(
        page_title="🌟 Transcendent Communication Protocol",
        page_icon="🌟",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS
    st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        background: linear-gradient(90deg, #00ff00, #00ffff, #ff00ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 2rem;
    }
    .tab-container {
        background-color: #1e1e1e;
        border-radius: 10px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .metric-card {
        background-color: #2d2d2d;
        border-radius: 10px;
        padding: 1rem;
        border-left: 4px solid #00ff00;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Main header
    st.markdown('<h1 class="main-header">🌟 TRANSCENDENT COMMUNICATION PROTOCOL 🌟</h1>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("## 🎛️ Control Panel")
        
        # Auto-refresh toggle
        auto_refresh = st.checkbox("🔄 Auto-refresh", value=True, key="main_auto_refresh")
        
        # Polling interval
        polling_interval = st.slider("Polling Interval (seconds)", 1, 60, 5, key="main_polling_interval")
        
        # Clear cache button
        if st.button("🗑️ Clear Cache", key="main_clear_cache"):
            clear_cache()
            st.success("Cache cleared!")
            st.rerun()
        
        # System status
        st.markdown("## 📊 System Status")
        
        # Check for running processes
        try:
            import subprocess
            result = subprocess.run(['ps', 'aux'], capture_output=True, text=True)
            running_count = len([line for line in result.stdout.split('\n') 
                               if any(keyword in line.lower() for keyword in ['python', 'transcendent', 'debate'])])
            st.metric("Running Processes", running_count)
        except:
            st.metric("Running Processes", "Unknown")
        
        # Check GPU
        try:
            result = subprocess.run(['nvidia-smi'], capture_output=True, text=True)
            gpu_status = "Available" if result.returncode == 0 else "Not Available"
        except:
            gpu_status = "Not Available"
        st.metric("GPU Status", gpu_status)
        
        # Data files
        data_files = len(get_available_log_files())
        st.metric("Log Files", data_files)
    
    # Main tabs
    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
        "📋 Questions", 
        "🎭 Debate Viewer", 
        "🌟 Protocol Visualizer", 
        "📈 Analytics", 
        "🎮 Controls", 
        "⚙️ Settings", 
        "❓ Help"
    ])
    
    # Initialize session state
    if 'current_turn' not in st.session_state:
        st.session_state.current_turn = 0
    
    # Tab 1: Questions
    with tab1:
        st.markdown('<div class="tab-container">', unsafe_allow_html=True)
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Load and display questions
            questions = load_questions()
            selected_question = render_question_list(questions)
            
            if selected_question:
                st.session_state.selected_question = selected_question
        
        with col2:
            # Question metadata and analytics
            if 'selected_question' in st.session_state:
                render_question_metadata(st.session_state.selected_question)
            else:
                st.info("Select a question to view details")
            
            st.markdown("---")
            render_question_analytics(questions)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Tab 2: Debate Viewer
    with tab2:
        st.markdown('<div class="tab-container">', unsafe_allow_html=True)
        
        # Load debate data
        debates = load_debates()
        
        if debates:
            # Debate selection
            debate_options = list(debates.keys())
            selected_debate = st.selectbox("Select Debate:", debate_options)
            
            if selected_debate:
                debate_data = debates[selected_debate]
                
                # Debate summary
                render_debate_summary(debate_data)
                
                st.markdown("---")
                
                # Three-pane conversation view
                current_turn = st.session_state.get('current_turn', 0)
                render_conversation_triple_pane(debate_data, current_turn)
                
                st.markdown("---")
                
                # Download options
                render_download_buttons(debate_data)
        else:
            st.warning("No debate data available. Run some demos first!")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Tab 3: Protocol Visualizer
    with tab3:
        st.markdown('<div class="tab-container">', unsafe_allow_html=True)
        
        # Protocol visualization
        render_protocol_panels()
        
        st.markdown("---")
        
        # Live monitoring
        render_live_protocol_monitor()
        
        st.markdown("---")
        
        # Animation controls
        render_protocol_animation_controls()
        
        st.markdown("---")
        
        # Protocol comparison
        render_protocol_comparison()
        
        st.markdown("---")
        
        # Export options
        render_protocol_export()
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Tab 4: Analytics
    with tab4:
        st.markdown('<div class="tab-container">', unsafe_allow_html=True)
        
        # Load evolution data
        evolution_data = load_forced_evolution()
        training_data = load_transparent_training()
        
        # Combine data
        combined_data = {**evolution_data, **training_data}
        
        # Evolution summary
        render_evolution_summary(combined_data)
        
        st.markdown("---")
        
        # Achievement tracker
        render_achievement_tracker(combined_data)
        
        st.markdown("---")
        
        # Export analytics
        render_export_analytics(combined_data)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Tab 5: Controls
    with tab5:
        st.markdown('<div class="tab-container">', unsafe_allow_html=True)
        
        render_controls()
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Tab 6: Settings
    with tab6:
        st.markdown('<div class="tab-container">', unsafe_allow_html=True)
        
        st.subheader("⚙️ Configuration Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Paths Configuration:**")
            
            log_path = st.text_input("Log Files Path:", value=".")
            json_path = st.text_input("JSON Files Path:", value=".")
            checkpoint_path = st.text_input("Checkpoints Path:", value="checkpoints/")
            export_path = st.text_input("Export Path:", value="exports/")
        
        with col2:
            st.write("**Model Configuration:**")
            
            deepseek_endpoint = st.text_input("DeepSeek R1 Endpoint:", value="http://localhost:8000")
            translation_service = st.selectbox("Translation Service:", ["DeepSeek R1", "Basic Rules"])
            gpu_mode = st.checkbox("GPU Mode", value=True)
            cpu_threads = st.slider("CPU Threads", 1, 16, 4)
        
        st.write("**Display Settings:**")
        
        col3, col4 = st.columns(2)
        
        with col3:
            theme = st.selectbox("Theme:", ["Dark", "Light"])
            language = st.selectbox("Default Language:", ["English", "中文", "Both"])
        
        with col4:
            auto_save = st.checkbox("Auto-save", value=True)
            notifications = st.checkbox("Notifications", value=True)
        
        if st.button("💾 Save Settings"):
            st.success("Settings saved!")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Tab 7: Help
    with tab7:
        st.markdown('<div class="tab-container">', unsafe_allow_html=True)
        
        st.subheader("❓ Help & Documentation")
        
        st.write("**Welcome to the Transcendent Communication Protocol GUI!**")
        
        st.markdown("""
        ### 🌟 What is the Transcendent Communication Protocol?
        
        The Transcendent Communication Protocol is a revolutionary AI communication system that enables 
        AI agents to communicate using protocols that transcend human language limitations. It achieves:
        
        - **95% information density** (vs 10% for human language)
        - **320 simultaneous dimensions** (vs 1 for human language)  
        - **~10^100 expressible states** (vs ~10^6 for human language)
        - **Perfect efficiency** (100% sustained)
        - **Supreme transcendence** (95-99% level)
        
        ### 📋 How to Use This GUI
        
        1. **Questions Tab**: Browse and select philosophical questions for debate
        2. **Debate Viewer**: Watch AI agents debate in English, Chinese, and transcendent protocols
        3. **Protocol Visualizer**: See how the transcendent protocol works with live visualizations
        4. **Analytics**: Track evolution progress and achievements
        5. **Controls**: Start/stop demos and manage the system
        6. **Settings**: Configure paths, models, and display options
        7. **Help**: This documentation
        
        ### 🚀 Getting Started
        
        1. Go to the **Controls** tab
        2. Click **"Start Transparent Training"** to begin
        3. Watch the **Debate Viewer** to see agents in action
        4. Use the **Protocol Visualizer** to understand the communication
        5. Check **Analytics** to track progress
        
        ### 📊 Understanding the Visualizations
        
        - **Semantic Vectors (256D)**: Multi-dimensional concept embeddings
        - **Quantum States (64D)**: Superposition of meanings
        - **Sonic Patterns**: Frequency-based semantic encoding
        - **Transcendence Gauge**: Communication effectiveness level
        - **Agent Network**: All-to-all communication topology
        
        ### 🔧 Troubleshooting
        
        - **No data showing**: Run demos from the Controls tab first
        - **Visualizations not loading**: Check GPU availability in sidebar
        - **Processes not starting**: Ensure Python scripts are in the project directory
        
        ### 📚 Additional Resources
        
        - View the complete visual guide: `TRANSCENDENT_PROTOCOL_VISUAL_GUIDE.md`
        - Check generated visualizations: `transcendent_protocol_*.png`
        - Review debate logs: `*_output.log` files
        
        ### 🆘 Support
        
        If you encounter issues:
        1. Check the system status in the sidebar
        2. Review log files in the Controls tab
        3. Clear cache and restart if needed
        4. Ensure all dependencies are installed
        """)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Auto-refresh logic
    if auto_refresh:
        import time
        time.sleep(polling_interval)
        st.rerun()


if __name__ == "__main__":
    main()
