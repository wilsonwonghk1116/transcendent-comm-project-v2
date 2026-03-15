"""
Real-time Debate Monitoring Dashboard for Transcendent Communication Evolution
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
import asyncio
import json
import time
from typing import Dict, List, Any, Optional
import logging

from ..environment.philosophical_debate_env import DebateOutcome, CommunicationProtocol
from ..evolution.communication_protocol_evolution import CommunicationMetrics
from ..environment.enhanced_philosophical_agents import PhilosophicalPersonality

logger = logging.getLogger(__name__)

class DebateDashboard:
    """
    Real-time dashboard for monitoring philosophical debates and communication evolution.
    """
    
    def __init__(self):
        self.dashboard_data = {
            "debates": [],
            "evolution_events": [],
            "agent_performance": {},
            "system_metrics": {},
            "transcendence_timeline": []
        }
        self.update_interval = 5  # seconds
        
    def run_dashboard(self):
        """Run the Streamlit dashboard."""
        st.set_page_config(
            page_title="Transcendent Communication Evolution Dashboard",
            page_icon="🧠",
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
        # Main title
        st.title("🧠 Transcendent Communication Evolution Dashboard")
        st.markdown("**Real-time monitoring of AI philosophical debates and communication protocol evolution**")
        
        # Sidebar controls
        self._create_sidebar()
        
        # Main dashboard sections
        self._create_overview_section()
        self._create_debate_monitoring_section()
        self._create_evolution_tracking_section()
        self._create_agent_performance_section()
        self._create_transcendence_analytics_section()
        self._create_system_monitoring_section()
        
        # Auto-refresh
        time.sleep(self.update_interval)
        st.rerun()
    
    def _create_sidebar(self):
        """Create sidebar controls."""
        st.sidebar.title("🎛️ Dashboard Controls")
        
        # Refresh interval
        refresh_interval = st.sidebar.slider(
            "Refresh Interval (seconds)",
            min_value=1,
            max_value=30,
            value=5,
            step=1
        )
        self.update_interval = refresh_interval
        
        # Data source selection
        st.sidebar.subheader("📊 Data Sources")
        show_debates = st.sidebar.checkbox("Show Debate Data", value=True)
        show_evolution = st.sidebar.checkbox("Show Evolution Data", value=True)
        show_agents = st.sidebar.checkbox("Show Agent Performance", value=True)
        show_system = st.sidebar.checkbox("Show System Metrics", value=True)
        
        # Filters
        st.sidebar.subheader("🔍 Filters")
        
        # Time range
        time_range = st.sidebar.selectbox(
            "Time Range",
            ["Last Hour", "Last 6 Hours", "Last 24 Hours", "All Time"],
            index=1
        )
        
        # Agent filter
        selected_agents = st.sidebar.multiselect(
            "Select Agents",
            [f"agent_{i+1}_{personality.value}" for i, personality in enumerate(PhilosophicalPersonality)],
            default=[]
        )
        
        # Protocol filter
        selected_protocols = st.sidebar.multiselect(
            "Select Protocols",
            [protocol.value for protocol in CommunicationProtocol],
            default=[]
        )
        
        # Store filters in session state
        st.session_state.filters = {
            "time_range": time_range,
            "selected_agents": selected_agents,
            "selected_protocols": selected_protocols,
            "show_debates": show_debates,
            "show_evolution": show_evolution,
            "show_agents": show_agents,
            "show_system": show_system
        }
    
    def _create_overview_section(self):
        """Create overview metrics section."""
        st.header("📈 Overview Metrics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Total Debates",
                value=len(self.dashboard_data["debates"]),
                delta=f"+{len(self.dashboard_data['debates'][-10:])} recent"
            )
        
        with col2:
            transcendence_achievements = sum(
                1 for debate in self.dashboard_data["debates"] 
                if debate.get("transcendence_achieved", False)
            )
            st.metric(
                label="Transcendence Achievements",
                value=transcendence_achievements,
                delta="🎉 Breakthrough!"
            )
        
        with col3:
            evolution_events = len(self.dashboard_data["evolution_events"])
            st.metric(
                label="Protocol Evolutions",
                value=evolution_events,
                delta=f"+{len(self.dashboard_data['evolution_events'][-5:])} recent"
            )
        
        with col4:
            avg_transcendence = np.mean([
                debate.get("average_transcendence", 0) 
                for debate in self.dashboard_data["debates"]
            ]) if self.dashboard_data["debates"] else 0
            st.metric(
                label="Avg Transcendence Score",
                value=f"{avg_transcendence:.3f}",
                delta="📊 Evolution"
            )
    
    def _create_debate_monitoring_section(self):
        """Create debate monitoring section."""
        st.header("🗣️ Live Debate Monitoring")
        
        if not self.dashboard_data["debates"]:
            st.info("No debate data available yet. Waiting for debates to begin...")
            return
        
        # Recent debates
        recent_debates = self.dashboard_data["debates"][-10:]
        
        # Create debate timeline
        if recent_debates:
            self._create_debate_timeline_chart(recent_debates)
        
        # Debate details table
        st.subheader("📋 Recent Debate Details")
        
        debate_df = pd.DataFrame([
            {
                "Topic ID": debate.get("topic_id", "Unknown"),
                "Participants": len(debate.get("participants", [])),
                "Moves": len(debate.get("moves", [])),
                "Winner": debate.get("winner", "None"),
                "Transcendence": "✅" if debate.get("transcendence_achieved", False) else "❌",
                "Duration (s)": debate.get("duration", 0),
                "Avg Efficiency": debate.get("communication_evolution", {}).get("average_efficiency", 0)
            }
            for debate in recent_debates
        ])
        
        st.dataframe(debate_df, use_container_width=True)
    
    def _create_evolution_tracking_section(self):
        """Create communication evolution tracking section."""
        st.header("🔄 Communication Evolution Tracking")
        
        if not self.dashboard_data["evolution_events"]:
            st.info("No evolution events recorded yet.")
            return
        
        # Evolution timeline
        evolution_df = pd.DataFrame(self.dashboard_data["evolution_events"])
        
        if not evolution_df.empty:
            # Protocol evolution chart
            fig = px.scatter(
                evolution_df,
                x="timestamp",
                y="success_metrics.overall_quality",
                color="new_protocol",
                size="success_metrics.transcendence_score",
                hover_data=["agent_id", "trigger", "old_protocol"],
                title="Protocol Evolution Success Over Time"
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Evolution success metrics
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("🎯 Evolution Success Rate")
                success_rate = evolution_df["success_metrics"].apply(
                    lambda x: x.get("overall_quality", 0) > 0.6
                ).mean()
                
                fig = go.Figure(go.Indicator(
                    mode = "gauge+number+delta",
                    value = success_rate * 100,
                    domain = {'x': [0, 1], 'y': [0, 1]},
                    title = {'text': "Success Rate (%)"},
                    gauge = {
                        'axis': {'range': [None, 100]},
                        'bar': {'color': "darkblue"},
                        'steps': [
                            {'range': [0, 50], 'color': "lightgray"},
                            {'range': [50, 80], 'color': "yellow"},
                            {'range': [80, 100], 'color': "green"}
                        ],
                        'threshold': {
                            'line': {'color': "red", 'width': 4},
                            'thickness': 0.75,
                            'value': 90
                        }
                    }
                ))
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                st.subheader("📊 Protocol Distribution")
                protocol_counts = evolution_df["new_protocol"].value_counts()
                
                fig = px.pie(
                    values=protocol_counts.values,
                    names=protocol_counts.index,
                    title="Current Protocol Distribution"
                )
                st.plotly_chart(fig, use_container_width=True)
    
    def _create_agent_performance_section(self):
        """Create agent performance monitoring section."""
        st.header("🤖 Agent Performance Analytics")
        
        if not self.dashboard_data["agent_performance"]:
            st.info("No agent performance data available yet.")
            return
        
        # Agent performance metrics
        agent_data = []
        for agent_id, performance in self.dashboard_data["agent_performance"].items():
            agent_data.append({
                "Agent ID": agent_id,
                "Personality": performance.get("personality", "Unknown"),
                "Current Protocol": performance.get("current_protocol", "Unknown"),
                "Total Evolutions": performance.get("total_evolutions", 0),
                "Success Rate": performance.get("success_rate", 0),
                "Debate Participation": performance.get("debate_participation", 0),
                "Transcendence Score": performance.get("transcendence_score", 0)
            })
        
        if agent_data:
            agent_df = pd.DataFrame(agent_data)
            
            # Agent performance heatmap
            st.subheader("🔥 Agent Performance Heatmap")
            
            heatmap_data = agent_df.set_index("Agent ID")[
                ["Success Rate", "Transcendence Score", "Total Evolutions"]
            ]
            
            fig = px.imshow(
                heatmap_data.T,
                title="Agent Performance Heatmap",
                color_continuous_scale="RdYlBu_r"
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Agent evolution paths
            st.subheader("🛤️ Agent Evolution Paths")
            
            for agent_id, performance in self.dashboard_data["agent_performance"].items():
                with st.expander(f"Agent {agent_id} - {performance.get('personality', 'Unknown')}"):
                    evolution_history = performance.get("evolution_history", [])
                    
                    if evolution_history:
                        evolution_df = pd.DataFrame(evolution_history)
                        
                        fig = px.line(
                            evolution_df,
                            x="timestamp",
                            y="success",
                            title=f"Evolution Success Timeline - {agent_id}",
                            markers=True
                        )
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.info("No evolution history available for this agent.")
    
    def _create_transcendence_analytics_section(self):
        """Create transcendence analytics section."""
        st.header("🌟 Transcendence Analytics")
        
        if not self.dashboard_data["transcendence_timeline"]:
            st.info("No transcendence data available yet.")
            return
        
        transcendence_df = pd.DataFrame(self.dashboard_data["transcendence_timeline"])
        
        if not transcendence_df.empty:
            # Transcendence score over time
            fig = px.line(
                transcendence_df,
                x="timestamp",
                y="transcendence_score",
                color="agent_id",
                title="Transcendence Score Evolution Over Time",
                markers=True
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Transcendence achievement distribution
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("📈 Transcendence Distribution")
                
                fig = px.histogram(
                    transcendence_df,
                    x="transcendence_score",
                    nbins=20,
                    title="Distribution of Transcendence Scores"
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                st.subheader("🎯 Transcendence by Protocol")
                
                protocol_transcendence = transcendence_df.groupby("protocol")["transcendence_score"].mean()
                
                fig = px.bar(
                    x=protocol_transcendence.index,
                    y=protocol_transcendence.values,
                    title="Average Transcendence by Communication Protocol"
                )
                st.plotly_chart(fig, use_container_width=True)
    
    def _create_system_monitoring_section(self):
        """Create system monitoring section."""
        st.header("💻 System Monitoring")
        
        system_stats = self.dashboard_data.get("system_metrics", {})
        
        if not system_stats:
            st.info("No system metrics available yet.")
            return
        
        # System metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            gpu_usage = system_stats.get("gpu_utilization", 0)
            st.metric(
                label="GPU Utilization",
                value=f"{gpu_usage:.1f}%",
                delta="🔥 High Performance" if gpu_usage > 80 else "⚡ Normal"
            )
        
        with col2:
            gpu_memory = system_stats.get("gpu_memory_usage", 0)
            st.metric(
                label="GPU Memory",
                value=f"{gpu_memory:.1f}%",
                delta="💾 Memory Usage"
            )
        
        with col3:
            cpu_usage = system_stats.get("cpu_utilization", 0)
            st.metric(
                label="CPU Utilization",
                value=f"{cpu_usage:.1f}%",
                delta="🧠 Processing"
            )
        
        with col4:
            temperature = system_stats.get("gpu_temperature", 0)
            st.metric(
                label="GPU Temperature",
                value=f"{temperature:.1f}°C",
                delta="🌡️ Thermal" if temperature > 70 else "❄️ Cool"
            )
        
        # System performance chart
        if "performance_history" in system_stats:
            perf_df = pd.DataFrame(system_stats["performance_history"])
            
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=perf_df["timestamp"],
                y=perf_df["gpu_utilization"],
                mode='lines+markers',
                name='GPU Utilization',
                line=dict(color='blue')
            ))
            
            fig.add_trace(go.Scatter(
                x=perf_df["timestamp"],
                y=perf_df["cpu_utilization"],
                mode='lines+markers',
                name='CPU Utilization',
                line=dict(color='red')
            ))
            
            fig.update_layout(
                title="System Performance Over Time",
                xaxis_title="Time",
                yaxis_title="Utilization (%)",
                hovermode='x unified'
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    def _create_debate_timeline_chart(self, debates: List[Dict[str, Any]]):
        """Create debate timeline chart."""
        debate_timeline = []
        
        for debate in debates:
            debate_timeline.append({
                "timestamp": debate.get("timestamp", time.time()),
                "topic_id": debate.get("topic_id", "Unknown"),
                "participants": len(debate.get("participants", [])),
                "transcendence": debate.get("transcendence_achieved", False),
                "efficiency": debate.get("communication_evolution", {}).get("average_efficiency", 0)
            })
        
        timeline_df = pd.DataFrame(debate_timeline)
        
        fig = px.scatter(
            timeline_df,
            x="timestamp",
            y="efficiency",
            size="participants",
            color="transcendence",
            hover_data=["topic_id"],
            title="Debate Timeline - Efficiency vs Transcendence",
            color_discrete_map={True: "gold", False: "blue"}
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def update_data(self, new_data: Dict[str, Any]):
        """Update dashboard data."""
        if "debate" in new_data:
            self.dashboard_data["debates"].append(new_data["debate"])
        
        if "evolution_event" in new_data:
            self.dashboard_data["evolution_events"].append(new_data["evolution_event"])
        
        if "agent_performance" in new_data:
            agent_id = new_data["agent_performance"]["agent_id"]
            self.dashboard_data["agent_performance"][agent_id] = new_data["agent_performance"]
        
        if "system_metrics" in new_data:
            self.dashboard_data["system_metrics"] = new_data["system_metrics"]
        
        if "transcendence_event" in new_data:
            self.dashboard_data["transcendence_timeline"].append(new_data["transcendence_event"])
    
    def get_dashboard_data(self) -> Dict[str, Any]:
        """Get current dashboard data."""
        return self.dashboard_data

def run_dashboard():
    """Run the dashboard application."""
    dashboard = DebateDashboard()
    dashboard.run_dashboard()

if __name__ == "__main__":
    run_dashboard()
