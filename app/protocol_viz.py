"""
Protocol visualization components
"""
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import torch
from typing import Dict, List, Any, Optional, Tuple
import streamlit as st


def plot_semantic(vector_256: np.ndarray, title: str = "🧠 Semantic Vectors (256D)") -> plt.Figure:
    """Plot 256-dimensional semantic vector as heatmap"""
    fig, ax = plt.subplots(figsize=(8, 6), facecolor='black')
    
    # Reshape to 16x16 for visualization
    reshaped = vector_256.reshape(16, 16)
    im = ax.imshow(reshaped, cmap='viridis', aspect='auto')
    
    ax.set_title(title, fontsize=12, color='white', fontweight='bold')
    ax.set_xlabel('Dimension X', color='white')
    ax.set_ylabel('Dimension Y', color='white')
    
    # Add colorbar
    cbar = plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.ax.tick_params(colors='white')
    
    # Add stats
    magnitude = np.linalg.norm(vector_256)
    variance = np.var(vector_256)
    ax.text(0.02, 0.98, f'Magnitude: {magnitude:.2f}\nVariance: {variance:.3f}',
            transform=ax.transAxes, va='top',
            bbox=dict(boxstyle='round', facecolor='black', alpha=0.7),
            fontsize=8, color='cyan')
    
    ax.tick_params(colors='white')
    plt.tight_layout()
    return fig


def plot_quantum(vector_64: np.ndarray, title: str = "⚛️ Quantum States (64D)") -> plt.Figure:
    """Plot 64-dimensional quantum states as bar chart"""
    fig, ax = plt.subplots(figsize=(8, 6), facecolor='black')
    
    indices = np.arange(len(vector_64))
    colors = plt.cm.plasma(np.abs(vector_64) / np.max(np.abs(vector_64)))
    
    ax.bar(indices, vector_64, color=colors, alpha=0.7)
    ax.set_title(title, fontsize=12, color='white', fontweight='bold')
    ax.set_xlabel('Quantum Dimension', color='white')
    ax.set_ylabel('State Value', color='white')
    ax.grid(True, alpha=0.3)
    
    # Add entanglement measure
    entanglement = np.var(vector_64)
    ax.text(0.02, 0.98, f'Entanglement: {entanglement:.3f}',
           transform=ax.transAxes, va='top',
           bbox=dict(boxstyle='round', facecolor='black', alpha=0.7),
           fontsize=8, color='lightgreen')
    
    ax.tick_params(colors='white')
    plt.tight_layout()
    return fig


def plot_sonic(frequencies: List[float], harmonics: List[float] = None, 
               title: str = "🎵 Sonic Frequencies") -> plt.Figure:
    """Plot sonic frequency patterns"""
    fig, ax = plt.subplots(figsize=(8, 6), facecolor='black')
    
    # Generate composite signal
    time = np.linspace(0, 2*np.pi, 1000)
    signal = np.zeros_like(time)
    
    # Add fundamental frequencies
    for freq in frequencies[:5]:
        signal += np.sin(freq * time)
    
    # Add harmonics
    if harmonics:
        for harmonic in harmonics[:3]:
            signal += 0.5 * np.sin(harmonic * time)
    
    ax.plot(time, signal, color='yellow', linewidth=2)
    ax.fill_between(time, signal, alpha=0.3, color='orange')
    ax.set_title(title, fontsize=12, color='white', fontweight='bold')
    ax.set_xlabel('Time', color='white')
    ax.set_ylabel('Amplitude', color='white')
    ax.grid(True, alpha=0.3)
    
    # Add frequency info
    freq_text = f"Frequencies: {frequencies[:3]}... Hz"
    if harmonics:
        freq_text += f"\nHarmonics: {harmonics[:2]}... Hz"
    ax.text(0.02, 0.98, freq_text,
           transform=ax.transAxes, va='top',
           bbox=dict(boxstyle='round', facecolor='black', alpha=0.7),
           fontsize=7, color='yellow')
    
    ax.tick_params(colors='white')
    plt.tight_layout()
    return fig


def plot_gauge(score: float, title: str = "🌟 Transcendence Level") -> plt.Figure:
    """Plot transcendence level as circular gauge"""
    fig, ax = plt.subplots(figsize=(6, 6), facecolor='black')
    
    # Create circular gauge
    theta = np.linspace(0, np.pi, 100)
    r = 1
    
    # Background arc
    ax.plot(r * np.cos(theta), r * np.sin(theta), 
           'gray', linewidth=10, alpha=0.3)
    
    # Filled arc based on transcendence score
    theta_filled = np.linspace(0, np.pi * score, 100)
    ax.plot(r * np.cos(theta_filled), r * np.sin(theta_filled),
           color='lime', linewidth=10)
    
    # Add indicator
    angle = np.pi * score
    ax.plot([0, r * np.cos(angle)], [0, r * np.sin(angle)],
           'yellow', linewidth=3, marker='o', markersize=10)
    
    # Add percentage text
    ax.text(0, -0.3, f'{score*100:.1f}%',
           ha='center', va='top', fontsize=20,
           fontweight='bold', color='lime')
    
    # Add level labels
    ax.text(-1.1, 0, '0%', ha='right', fontsize=9, color='white')
    ax.text(1.1, 0, '100%', ha='left', fontsize=9, color='white')
    
    # Determine transcendence level
    if score > 0.9:
        level = 'SUPREME'
        level_color = 'gold'
    elif score > 0.7:
        level = 'HIGH'
        level_color = 'lime'
    elif score > 0.5:
        level = 'MODERATE'
        level_color = 'yellow'
    else:
        level = 'LOW'
        level_color = 'orange'
    
    ax.text(0, -0.6, level, ha='center', va='top',
           fontsize=14, fontweight='bold', color=level_color)
    
    ax.set_xlim(-1.5, 1.5)
    ax.set_ylim(-1, 1.2)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_title(title, fontsize=12, color='white', fontweight='bold')
    
    plt.tight_layout()
    return fig


def plot_network(agent_stats: Dict[str, Dict[str, Any]], 
                title: str = "🤖 Agent Communication Network") -> plt.Figure:
    """Plot agent communication network"""
    fig, ax = plt.subplots(figsize=(8, 8), facecolor='black')
    
    num_agents = len(agent_stats)
    if num_agents == 0:
        ax.text(0.5, 0.5, 'No agent data available', ha='center', va='center',
               transform=ax.transAxes, fontsize=14, color='white')
        ax.set_title(title, fontsize=12, color='white', fontweight='bold')
        return fig
    
    # Arrange agents in a circle
    angles = np.linspace(0, 2*np.pi, num_agents, endpoint=False)
    x = np.cos(angles)
    y = np.sin(angles)
    
    # Draw connections (all agents can communicate)
    for i in range(num_agents):
        for j in range(i+1, num_agents):
            ax.plot([x[i], x[j]], [y[i], y[j]],
                   'cyan', alpha=0.2, linewidth=0.5)
    
    # Draw agent nodes
    personalities = list(agent_stats.keys())
    colors = plt.cm.rainbow(np.linspace(0, 1, num_agents))
    
    for i, (xi, yi, personality, color) in enumerate(zip(x, y, personalities, colors)):
        circle = plt.Circle((xi, yi), 0.15, color=color, alpha=0.8)
        ax.add_patch(circle)
        ax.text(xi, yi, str(i+1), ha='center', va='center',
               fontsize=10, fontweight='bold', color='white')
        
        # Add personality label
        label_x = xi * 1.4
        label_y = yi * 1.4
        ax.text(label_x, label_y, personality,
               ha='center', va='center', fontsize=7, color='white')
    
    ax.set_xlim(-2, 2)
    ax.set_ylim(-2, 2)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_title(title, fontsize=12, color='white', fontweight='bold')
    
    plt.tight_layout()
    return fig


def create_protocol_flow_diagram() -> plt.Figure:
    """Create the transcendent communication flow diagram"""
    fig, ax = plt.subplots(figsize=(12, 4), facecolor='black')
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis('off')
    
    # Agent 1 (Sender)
    agent1_box = patches.FancyBboxPatch((0.5, 2), 1.5, 1.5, 
                                      boxstyle="round,pad=0.1", 
                                      edgecolor='cyan', facecolor='darkblue', linewidth=2)
    ax.add_patch(agent1_box)
    ax.text(1.25, 2.75, '🤖 Agent 1\n(Sender)', ha='center', va='center', 
           fontsize=10, color='white', fontweight='bold')
    
    # Encoding process
    encoding_box = patches.FancyBboxPatch((2.5, 2), 1.5, 1.5,
                                        boxstyle="round,pad=0.1",
                                        edgecolor='yellow', facecolor='darkgreen', linewidth=2)
    ax.add_patch(encoding_box)
    ax.text(3.25, 2.75, '🔄 Encode\nto\nTranscendent', ha='center', va='center',
           fontsize=9, color='white', fontweight='bold')
    
    # Transcendent protocol space
    protocol_box = patches.FancyBboxPatch((4.5, 1.5), 2, 2.5,
                                        boxstyle="round,pad=0.1",
                                        edgecolor='magenta', facecolor='purple', linewidth=3)
    ax.add_patch(protocol_box)
    ax.text(5.5, 3.5, '🌟 TRANSCENDENT\nPROTOCOL', ha='center', va='top',
           fontsize=11, color='white', fontweight='bold')
    
    # Show protocol components
    ax.text(5.5, 2.8, '🧠 Semantic (256D)', ha='center', fontsize=8, color='cyan')
    ax.text(5.5, 2.4, '⚛️  Quantum (64D)', ha='center', fontsize=8, color='lightgreen')
    ax.text(5.5, 2.0, '🎵 Sonic (440-840Hz)', ha='center', fontsize=8, color='yellow')
    
    # Decoding process
    decoding_box = patches.FancyBboxPatch((7, 2), 1.5, 1.5,
                                        boxstyle="round,pad=0.1",
                                        edgecolor='yellow', facecolor='darkgreen', linewidth=2)
    ax.add_patch(decoding_box)
    ax.text(7.75, 2.75, '🔄 Decode\nfrom\nTranscendent', ha='center', va='center',
           fontsize=9, color='white', fontweight='bold')
    
    # Agent 2 (Receiver)
    agent2_box = patches.FancyBboxPatch((9, 2), 1.5, 1.5,
                                      boxstyle="round,pad=0.1",
                                      edgecolor='cyan', facecolor='darkblue', linewidth=2)
    ax.add_patch(agent2_box)
    ax.text(9.75, 2.75, '🤖 Agent 2\n(Receiver)', ha='center', va='center',
           fontsize=10, color='white', fontweight='bold')
    
    # Arrows showing flow
    arrow_props = dict(arrowstyle='->', lw=3, color='yellow')
    ax.annotate('', xy=(2.5, 2.75), xytext=(2, 2.75), arrowprops=arrow_props)
    ax.annotate('', xy=(4.5, 2.75), xytext=(4, 2.75), arrowprops=arrow_props)
    ax.annotate('', xy=(7, 2.75), xytext=(6.5, 2.75), arrowprops=arrow_props)
    ax.annotate('', xy=(9, 2.75), xytext=(8.5, 2.75), arrowprops=arrow_props)
    
    ax.set_title('🌟 TRANSCENDENT COMMUNICATION FLOW', fontsize=16, fontweight='bold', color='cyan')
    plt.tight_layout()
    return fig


def generate_sample_protocol_data() -> Dict[str, Any]:
    """Generate sample protocol data for visualization"""
    return {
        "semantic_vector": np.random.randn(256) * 0.5 + np.sin(np.linspace(0, 10, 256)),
        "quantum_states": np.random.randn(64) * 0.3,
        "frequencies": [440, 540, 640, 740, 840],
        "harmonics": [880, 1320, 1760],
        "transcendence_score": 0.95,
        "agent_stats": {
            "analytical": {"transcendence": 0.92, "efficiency": 0.98},
            "transcendental": {"transcendence": 0.95, "efficiency": 0.99},
            "existential": {"transcendence": 0.89, "efficiency": 0.97},
            "pragmatic": {"transcendence": 0.94, "efficiency": 0.99},
            "scientific": {"transcendence": 0.91, "efficiency": 0.98},
            "mystical": {"transcendence": 0.96, "efficiency": 0.99},
            "skeptical": {"transcendence": 0.88, "efficiency": 0.97},
            "idealistic": {"transcendence": 0.93, "efficiency": 0.98},
            "nihilistic": {"transcendence": 0.90, "efficiency": 0.98},
            "holistic": {"transcendence": 0.94, "efficiency": 0.99}
        }
    }
