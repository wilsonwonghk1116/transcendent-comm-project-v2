"""
Protocol visualizer component
"""
import streamlit as st
import matplotlib.pyplot as plt
import numpy as np
from typing import Dict, List, Any, Optional
from ..protocol_viz import (
    plot_semantic, plot_quantum, plot_sonic, plot_gauge, 
    plot_network, create_protocol_flow_diagram, generate_sample_protocol_data
)


def render_protocol_panels(protocol_frame: Dict[str, Any] = None):
    """Render all protocol visualization panels"""
    
    if protocol_frame is None:
        protocol_frame = generate_sample_protocol_data()
    
    st.subheader("🌟 Transcendent Protocol Visualization")
    
    # Protocol flow diagram
    st.write("**Communication Flow:**")
    flow_fig = create_protocol_flow_diagram()
    st.pyplot(flow_fig)
    plt.close(flow_fig)
    
    # Main visualization panels
    col1, col2 = st.columns(2)
    
    with col1:
        # Semantic vectors
        semantic_fig = plot_semantic(protocol_frame['semantic_vector'])
        st.pyplot(semantic_fig)
        plt.close(semantic_fig)
        
        # Quantum states
        quantum_fig = plot_quantum(protocol_frame['quantum_states'])
        st.pyplot(quantum_fig)
        plt.close(quantum_fig)
    
    with col2:
        # Sonic patterns
        sonic_fig = plot_sonic(
            protocol_frame['frequencies'], 
            protocol_frame['harmonics']
        )
        st.pyplot(sonic_fig)
        plt.close(sonic_fig)
        
        # Transcendence gauge
        gauge_fig = plot_gauge(protocol_frame['transcendence_score'])
        st.pyplot(gauge_fig)
        plt.close(gauge_fig)
    
    # Agent network
    st.write("**Agent Communication Network:**")
    network_fig = plot_network(protocol_frame['agent_stats'])
    st.pyplot(network_fig)
    plt.close(network_fig)


def render_live_protocol_monitor():
    """Render live protocol monitoring"""
    st.subheader("📡 Live Protocol Monitor")
    
    # Control panel
    col1, col2, col3 = st.columns(3)
    
    with col1:
        auto_refresh = st.checkbox("🔄 Auto-refresh", value=True, key="live_monitor_auto_refresh")
    
    with col2:
        refresh_interval = st.selectbox(
            "Refresh interval:",
            [1, 2, 5, 10, 30],
            index=2,
            key="live_monitor_refresh_interval"
        )
    
    with col3:
        if st.button("🔄 Manual Refresh", key="live_monitor_manual_refresh"):
            st.rerun()
    
    # Live data display
    if auto_refresh:
        st.info(f"Auto-refreshing every {refresh_interval} seconds...")
        # In a real implementation, this would poll for live data
    
    # Protocol status
    st.write("**Protocol Status:**")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Active Agents", "10", "0")
    
    with col2:
        st.metric("Transcendent Moves", "1,247", "23")
    
    with col3:
        st.metric("Avg Transcendence", "0.947", "0.012")
    
    with col4:
        st.metric("Protocol Efficiency", "99.2%", "0.3%")
    
    # Recent transcendent communications
    st.write("**Recent Transcendent Communications:**")
    
    # Sample recent communications
    recent_comms = [
        {
            "agent": "transcendent_agent_4_pragmatic",
            "transcendence": 0.988,
            "protocol": "transcendent",
            "timestamp": "2025-09-28 10:05:07"
        },
        {
            "agent": "transcendent_agent_3_existential", 
            "transcendence": 0.969,
            "protocol": "transcendent",
            "timestamp": "2025-09-28 10:05:07"
        },
        {
            "agent": "transcendent_agent_1_analytical",
            "transcendence": 0.915,
            "protocol": "transcendent", 
            "timestamp": "2025-09-28 10:05:07"
        }
    ]
    
    for comm in recent_comms:
        with st.expander(f"🤖 {comm['agent']} - {comm['transcendence']:.3f} transcendence"):
            st.write(f"**Protocol:** {comm['protocol']}")
            st.write(f"**Timestamp:** {comm['timestamp']}")
            st.write(f"**Transcendence Level:** {comm['transcendence']:.3f}")
            
            if comm['transcendence'] > 0.95:
                st.success("🌟 Supreme transcendence achieved!")
            elif comm['transcendence'] > 0.8:
                st.info("🌟 High transcendence level")
            else:
                st.warning("🌟 Moderate transcendence level")


def render_protocol_animation_controls():
    """Render controls for protocol animation"""
    st.subheader("🎬 Protocol Animation Controls")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        animate = st.checkbox("🎬 Enable Animation", value=False, key="animation_enable")
    
    with col2:
        animation_speed = st.slider("Animation Speed", 0.1, 2.0, 1.0, 0.1, key="animation_speed")
    
    with col3:
        frame_count = st.slider("Frames to Animate", 1, 50, 10, key="animation_frames")
    
    if animate:
        st.info(f"Animating {frame_count} frames at {animation_speed}x speed...")
        
        # Create animation placeholder
        animation_placeholder = st.empty()
        
        # Generate animated frames
        for frame in range(frame_count):
            # Generate slightly different protocol data for each frame
            protocol_data = generate_sample_protocol_data()
            
            # Add some variation
            protocol_data['semantic_vector'] += np.random.randn(256) * 0.1
            protocol_data['quantum_states'] += np.random.randn(64) * 0.05
            protocol_data['transcendence_score'] = min(1.0, protocol_data['transcendence_score'] + np.random.randn() * 0.01)
            
            # Update visualization
            with animation_placeholder.container():
                render_protocol_panels(protocol_data)
            
            # Wait for animation speed
            import time
            time.sleep(1.0 / animation_speed)
    
    # Pin frame option
    if st.button("📌 Pin Current Frame", key="pin_frame_button"):
        st.session_state.pinned_frame = generate_sample_protocol_data()
        st.success("Frame pinned! Use 'View Pinned Frame' to see it.")
    
    if 'pinned_frame' in st.session_state:
        if st.button("👁️ View Pinned Frame", key="view_pinned_frame_button"):
            render_protocol_panels(st.session_state.pinned_frame)


def render_protocol_comparison():
    """Render protocol comparison visualization"""
    st.subheader("📊 Protocol Comparison")
    
    # Generate comparison data
    protocols = ['Human Language', 'Vector Embedding', 'Sonic Code', 'Transcendent']
    efficiency = [0.1, 0.4, 0.7, 0.95]
    information_density = [10, 40, 70, 95]
    dimensions = [1, 256, 5, 320]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Communication Efficiency:**")
        fig, ax = plt.subplots(figsize=(8, 6), facecolor='black')
        bars = ax.bar(protocols, efficiency, color=['red', 'orange', 'yellow', 'lime'], alpha=0.7)
        ax.set_ylabel('Efficiency', color='white')
        ax.set_ylim(0, 1)
        ax.tick_params(colors='white')
        ax.set_facecolor('black')
        
        for bar, eff in zip(bars, efficiency):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{eff:.1f}', ha='center', va='bottom', color='white', fontweight='bold')
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
    
    with col2:
        st.write("**Information Density:**")
        fig, ax = plt.subplots(figsize=(8, 6), facecolor='black')
        bars = ax.bar(protocols, information_density, color=['red', 'orange', 'yellow', 'lime'], alpha=0.7)
        ax.set_ylabel('Information Density (%)', color='white')
        ax.set_ylim(0, 100)
        ax.tick_params(colors='white')
        ax.set_facecolor('black')
        
        for bar, density in zip(bars, information_density):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{density}%', ha='center', va='bottom', color='white', fontweight='bold')
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
    
    # Dimensions comparison
    st.write("**Communication Dimensions:**")
    fig, ax = plt.subplots(figsize=(10, 6), facecolor='black')
    bars = ax.bar(protocols, dimensions, color=['red', 'orange', 'yellow', 'lime'], alpha=0.7)
    ax.set_ylabel('Dimensions', color='white')
    ax.set_yscale('log')
    ax.tick_params(colors='white')
    ax.set_facecolor('black')
    
    for bar, dim in zip(bars, dimensions):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
               f'{dim}', ha='center', va='bottom', color='white', fontweight='bold')
    
    plt.xticks(rotation=45)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


def render_protocol_export():
    """Render protocol export options"""
    st.subheader("💾 Protocol Export")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Export Current Visualization:**")
        
        if st.button("📊 Export as PNG", key="export_png"):
            st.info("PNG export functionality would be implemented here")
        
        if st.button("📈 Export as SVG", key="export_svg"):
            st.info("SVG export functionality would be implemented here")
        
        if st.button("📋 Export Data as JSON", key="export_json"):
            protocol_data = generate_sample_protocol_data()
            json_data = {
                "semantic_vector": protocol_data['semantic_vector'].tolist(),
                "quantum_states": protocol_data['quantum_states'].tolist(),
                "frequencies": protocol_data['frequencies'],
                "harmonics": protocol_data['harmonics'],
                "transcendence_score": protocol_data['transcendence_score'],
                "agent_stats": protocol_data['agent_stats']
            }
            st.download_button(
                label="Download Protocol Data",
                data=str(json_data),
                file_name="protocol_data.json",
                mime="application/json"
            )
    
    with col2:
        st.write("**Export Options:**")
        
        include_semantic = st.checkbox("Include Semantic Vectors", value=True, key="export_semantic")
        include_quantum = st.checkbox("Include Quantum States", value=True, key="export_quantum")
        include_sonic = st.checkbox("Include Sonic Patterns", value=True, key="export_sonic")
        include_network = st.checkbox("Include Agent Network", value=True, key="export_network")
        
        if st.button("🎯 Export Selected Components", key="export_selected"):
            export_data = {}
            protocol_data = generate_sample_protocol_data()
            
            if include_semantic:
                export_data['semantic'] = protocol_data['semantic_vector'].tolist()
            if include_quantum:
                export_data['quantum'] = protocol_data['quantum_states'].tolist()
            if include_sonic:
                export_data['sonic'] = {
                    'frequencies': protocol_data['frequencies'],
                    'harmonics': protocol_data['harmonics']
                }
            if include_network:
                export_data['network'] = protocol_data['agent_stats']
            
            st.download_button(
                label="Download Selected Data",
                data=str(export_data),
                file_name="selected_protocol_data.json",
                mime="application/json"
            )
