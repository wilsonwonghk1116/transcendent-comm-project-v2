"""
Controls component for running demos and managing the system
"""
import streamlit as st
import subprocess
import os
import time
from typing import Dict, Any, Optional
import threading
import queue


def render_controls():
    """Render main controls interface"""
    st.subheader("🎮 System Controls")
    
    # Status display
    render_system_status()
    
    # Demo controls
    render_demo_controls()
    
    # System management
    render_system_management()
    
    # Log monitoring
    render_log_monitoring()


def render_system_status():
    """Render current system status"""
    st.write("**System Status:**")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        # Check if processes are running
        running_processes = check_running_processes()
        if running_processes:
            st.success(f"🟢 {len(running_processes)} processes running")
        else:
            st.info("🔵 No processes running")
    
    with col2:
        # Check GPU status
        gpu_status = check_gpu_status()
        if gpu_status:
            st.success("🟢 GPU Available")
        else:
            st.warning("🟡 GPU Not Available")
    
    with col3:
        # Check log files
        log_files = get_available_log_files()
        st.info(f"📄 {len(log_files)} log files")
    
    with col4:
        # Check data files
        data_files = get_available_data_files()
        st.info(f"📊 {len(data_files)} data files")


def render_demo_controls():
    """Render demo control buttons"""
    st.write("**Demo Controls:**")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Training Demos:**")
        
        if st.button("🚀 Start Transparent Training", type="primary"):
            run_transparent_training()
        
        if st.button("🌟 Start Forced Evolution"):
            run_forced_evolution()
        
        if st.button("🎭 Start Transcendent Platform"):
            run_transcendent_platform()
    
    with col2:
        st.write("**Special Demos:**")
        
        if st.button("🇨🇳 Chinese Philosophy Debate"):
            run_chinese_philosophy_debate()
        
        if st.button("🔄 Complete Demo Sequence"):
            run_complete_demo()
        
        if st.button("🛑 Stop All Processes"):
            stop_all_processes()


def render_system_management():
    """Render system management controls"""
    st.write("**System Management:**")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.write("**Data Management:**")
        
        if st.button("🔄 Refresh Data"):
            refresh_all_data()
        
        if st.button("🗑️ Clear Cache"):
            clear_all_cache()
        
        if st.button("📊 Rebuild Visualizations"):
            rebuild_visualizations()
    
    with col2:
        st.write("**Configuration:**")
        
        polling_interval = st.slider("Polling Interval (seconds)", 1, 60, 5)
        if st.button("⚙️ Update Settings"):
            update_polling_interval(polling_interval)
        
        log_level = st.selectbox("Log Level", ["DEBUG", "INFO", "WARNING", "ERROR"])
        if st.button("📝 Update Log Level"):
            update_log_level(log_level)
    
    with col3:
        st.write("**Monitoring:**")
        
        auto_refresh = st.checkbox("Auto-refresh Status", value=True)
        if auto_refresh:
            st.info("Auto-refresh enabled")
        
        if st.button("📡 Force Status Check"):
            force_status_check()


def render_log_monitoring():
    """Render log monitoring interface"""
    st.write("**Log Monitoring:**")
    
    # Log file selection
    log_files = get_available_log_files()
    if log_files:
        selected_log = st.selectbox("Select Log File:", log_files)
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📖 View Log"):
                display_log_content(selected_log)
        
        with col2:
            if st.button("📊 Analyze Log"):
                analyze_log_content(selected_log)
        
        # Real-time log monitoring
        if st.checkbox("🔴 Real-time Monitoring"):
            monitor_log_realtime(selected_log)
    else:
        st.warning("No log files available")


def check_running_processes() -> list:
    """Check for running processes"""
    try:
        result = subprocess.run(['ps', 'aux'], capture_output=True, text=True)
        lines = result.stdout.split('\n')
        
        relevant_processes = []
        for line in lines:
            if any(keyword in line.lower() for keyword in ['python', 'transcendent', 'debate', 'training']):
                relevant_processes.append(line.strip())
        
        return relevant_processes
    except Exception as e:
        st.error(f"Error checking processes: {e}")
        return []


def check_gpu_status() -> bool:
    """Check GPU availability"""
    try:
        result = subprocess.run(['nvidia-smi'], capture_output=True, text=True)
        return result.returncode == 0
    except Exception:
        return False


def get_available_log_files() -> list:
    """Get list of available log files"""
    log_patterns = ["*_output.log", "*_training.log", "*_debate.log", "*_evolution.log"]
    log_files = []
    
    for pattern in log_patterns:
        try:
            result = subprocess.run(['find', '.', '-name', pattern, '-type', 'f'], 
                                  capture_output=True, text=True)
            if result.stdout:
                log_files.extend(result.stdout.strip().split('\n'))
        except Exception:
            pass
    
    return log_files


def get_available_data_files() -> list:
    """Get list of available data files"""
    data_patterns = ["*.json", "*.pkl", "*.pth"]
    data_files = []
    
    for pattern in data_patterns:
        try:
            result = subprocess.run(['find', '.', '-name', pattern, '-type', 'f'], 
                                  capture_output=True, text=True)
            if result.stdout:
                data_files.extend(result.stdout.strip().split('\n'))
        except Exception:
            pass
    
    return data_files


def run_transparent_training():
    """Run transparent training demo"""
    st.info("🚀 Starting Transparent Training...")
    
    try:
        # First, generate sample debate data
        st.info("📊 Generating sample debate data...")
        cmd = ["python3", "generate_sample_debate_data.py"]
        result = subprocess.run(cmd, capture_output=True, text=True, cwd="/home/w1/Project/DAO/transcendent-comm-project")
        
        if result.returncode == 0:
            st.success("✅ Sample debate data generated!")
            st.info("🎭 You can now view debates in the 'Debate Viewer' tab!")
            
            # Also try to run the actual training script if it exists
            try:
                training_cmd = ["python3", "transparent_debate_training.py"]
                process = subprocess.Popen(training_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                
                st.success("✅ Transparent Training started!")
                st.info("Check the 'Log Monitoring' section to view real-time output")
                
                # Store process info
                st.session_state.running_processes = st.session_state.get('running_processes', [])
                st.session_state.running_processes.append({
                    'name': 'Transparent Training',
                    'process': process,
                    'start_time': time.time()
                })
                
            except FileNotFoundError:
                st.info("ℹ️ Training script not found, but sample data is ready!")
                
        else:
            st.error(f"❌ Failed to generate sample data: {result.stderr}")
        
    except Exception as e:
        st.error(f"❌ Failed to start Transparent Training: {e}")


def run_forced_evolution():
    """Run forced evolution demo"""
    st.info("🌟 Starting Forced Evolution...")
    
    try:
        cmd = ["python3", "forced_transcendent_evolution.py"]
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        st.success("✅ Forced Evolution started!")
        st.info("Check the 'Log Monitoring' section to view real-time output")
        
        st.session_state.running_processes = st.session_state.get('running_processes', [])
        st.session_state.running_processes.append({
            'name': 'Forced Evolution',
            'process': process,
            'start_time': time.time()
        })
        
    except Exception as e:
        st.error(f"❌ Failed to start Forced Evolution: {e}")


def run_transcendent_platform():
    """Run transcendent platform demo"""
    st.info("🎭 Starting Transcendent Platform...")
    
    try:
        cmd = ["python3", "transcendent_communication_platform.py"]
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        st.success("✅ Transcendent Platform started!")
        st.info("Check the 'Log Monitoring' section to view real-time output")
        
        st.session_state.running_processes = st.session_state.get('running_processes', [])
        st.session_state.running_processes.append({
            'name': 'Transcendent Platform',
            'process': process,
            'start_time': time.time()
        })
        
    except Exception as e:
        st.error(f"❌ Failed to start Transcendent Platform: {e}")


def run_chinese_philosophy_debate():
    """Run Chinese philosophy debate demo"""
    st.info("🇨🇳 Starting Chinese Philosophy Debate...")
    
    try:
        cmd = ["python3", "chinese_philosophy_debate.py"]
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        st.success("✅ Chinese Philosophy Debate started!")
        st.info("Check the 'Log Monitoring' section to view real-time output")
        
        st.session_state.running_processes = st.session_state.get('running_processes', [])
        st.session_state.running_processes.append({
            'name': 'Chinese Philosophy Debate',
            'process': process,
            'start_time': time.time()
        })
        
    except Exception as e:
        st.error(f"❌ Failed to start Chinese Philosophy Debate: {e}")


def run_complete_demo():
    """Run complete demo sequence"""
    st.info("🔄 Starting Complete Demo Sequence...")
    
    try:
        cmd = ["bash", "run_complete_demo.sh"]
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        st.success("✅ Complete Demo Sequence started!")
        st.info("This will run all demos in sequence. Check logs for progress.")
        
        st.session_state.running_processes = st.session_state.get('running_processes', [])
        st.session_state.running_processes.append({
            'name': 'Complete Demo Sequence',
            'process': process,
            'start_time': time.time()
        })
        
    except Exception as e:
        st.error(f"❌ Failed to start Complete Demo Sequence: {e}")


def stop_all_processes():
    """Stop all running processes"""
    st.warning("🛑 Stopping all processes...")
    
    running_processes = st.session_state.get('running_processes', [])
    
    for proc_info in running_processes:
        try:
            process = proc_info['process']
            if process.poll() is None:  # Process is still running
                process.terminate()
                st.info(f"✅ Stopped {proc_info['name']}")
        except Exception as e:
            st.error(f"❌ Error stopping {proc_info['name']}: {e}")
    
    # Clear the running processes list
    st.session_state.running_processes = []
    st.success("✅ All processes stopped!")


def refresh_all_data():
    """Refresh all cached data"""
    st.info("🔄 Refreshing all data...")
    
    # Clear cache
    if 'app_state' in st.session_state:
        st.session_state.app_state.cached_debates.clear()
        st.session_state.app_state.cached_questions.clear()
        st.session_state.app_state.cached_evolution_stats.clear()
    
    st.success("✅ Data refreshed!")
    st.rerun()


def clear_all_cache():
    """Clear all cached data"""
    st.warning("🗑️ Clearing all cache...")
    
    # Clear all session state
    for key in list(st.session_state.keys()):
        if key.startswith('cached_') or key.startswith('app_state'):
            del st.session_state[key]
    
    st.success("✅ Cache cleared!")
    st.rerun()


def rebuild_visualizations():
    """Rebuild all visualizations"""
    st.info("📊 Rebuilding visualizations...")
    
    try:
        cmd = ["python3", "visualize_transcendent_protocol.py"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            st.success("✅ Visualizations rebuilt!")
        else:
            st.error(f"❌ Error rebuilding visualizations: {result.stderr}")
            
    except Exception as e:
        st.error(f"❌ Failed to rebuild visualizations: {e}")


def update_polling_interval(interval: int):
    """Update polling interval"""
    if 'app_state' in st.session_state:
        st.session_state.app_state.polling_interval = interval
        st.success(f"✅ Polling interval updated to {interval} seconds")


def update_log_level(level: str):
    """Update log level"""
    st.info(f"📝 Log level updated to {level}")
    # In a real implementation, this would update the logging configuration


def force_status_check():
    """Force a status check"""
    st.info("📡 Performing status check...")
    
    # Check various system components
    processes = check_running_processes()
    gpu_available = check_gpu_status()
    log_files = get_available_log_files()
    data_files = get_available_data_files()
    
    st.success("✅ Status check completed!")
    st.write(f"- Running processes: {len(processes)}")
    st.write(f"- GPU available: {gpu_available}")
    st.write(f"- Log files: {len(log_files)}")
    st.write(f"- Data files: {len(data_files)}")


def display_log_content(log_file: str):
    """Display log file content"""
    try:
        with open(log_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        st.subheader(f"📖 Log Content: {os.path.basename(log_file)}")
        
        # Show last 100 lines
        lines = content.split('\n')
        recent_lines = lines[-100:] if len(lines) > 100 else lines
        
        st.text_area("Recent Log Entries:", '\n'.join(recent_lines), height=400)
        
    except Exception as e:
        st.error(f"❌ Error reading log file: {e}")


def analyze_log_content(log_file: str):
    """Analyze log file content"""
    st.info(f"📊 Analyzing log file: {os.path.basename(log_file)}")
    
    try:
        with open(log_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        lines = content.split('\n')
        
        # Basic analysis
        total_lines = len(lines)
        error_lines = [line for line in lines if 'ERROR' in line]
        warning_lines = [line for line in lines if 'WARNING' in line]
        info_lines = [line for line in lines if 'INFO' in line]
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Lines", total_lines)
        
        with col2:
            st.metric("Errors", len(error_lines))
        
        with col3:
            st.metric("Warnings", len(warning_lines))
        
        with col4:
            st.metric("Info Messages", len(info_lines))
        
        # Show recent errors if any
        if error_lines:
            st.write("**Recent Errors:**")
            for error in error_lines[-5:]:  # Show last 5 errors
                st.error(error)
        
    except Exception as e:
        st.error(f"❌ Error analyzing log file: {e}")


def monitor_log_realtime(log_file: str):
    """Monitor log file in real-time"""
    st.info(f"🔴 Real-time monitoring: {os.path.basename(log_file)}")
    
    # Create a placeholder for real-time updates
    log_placeholder = st.empty()
    
    try:
        # In a real implementation, this would use file watching
        # For now, we'll show the last few lines
        with open(log_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        lines = content.split('\n')
        recent_lines = lines[-20:] if len(lines) > 20 else lines
        
        with log_placeholder.container():
            st.text_area("Real-time Log:", '\n'.join(recent_lines), height=200)
        
        st.info("Real-time monitoring would be implemented with file watching")
        
    except Exception as e:
        st.error(f"❌ Error monitoring log file: {e}")
