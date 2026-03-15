"""
Debate viewer component with EN/中文/Transcendent columns
"""
import streamlit as st
from typing import Dict, List, Any, Optional
import json
from datetime import datetime


def render_conversation_triple_pane(debate_data: Dict[str, Any], turn_idx: int = 0):
    """Render conversation in three synchronized columns"""
    
    if not debate_data or 'moves' not in debate_data:
        st.warning("No debate data available")
        return
    
    moves = debate_data['moves']
    if turn_idx >= len(moves):
        turn_idx = len(moves) - 1
    
    # Timeline scrubber
    st.subheader("⏱️ Debate Timeline")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if st.button("⏮️ Previous"):
            if turn_idx > 0:
                st.session_state.current_turn = turn_idx - 1
                st.rerun()
    
    with col2:
        current_turn = st.slider(
            "Turn", 
            min_value=0, 
            max_value=len(moves)-1, 
            value=turn_idx,
            key="turn_slider"
        )
        if current_turn != turn_idx:
            st.session_state.current_turn = current_turn
            st.rerun()
    
    with col3:
        if st.button("⏭️ Next"):
            if turn_idx < len(moves) - 1:
                st.session_state.current_turn = turn_idx + 1
                st.rerun()
    
    # Three-column layout
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("🇺🇸 English")
        render_english_column(moves, turn_idx)
    
    with col2:
        st.subheader("🇨🇳 中文")
        render_chinese_column(moves, turn_idx)
    
    with col3:
        st.subheader("🌟 Transcendent")
        render_transcendent_column(moves, turn_idx)


def render_english_column(moves: List[Dict[str, Any]], turn_idx: int):
    """Render English conversation column"""
    if turn_idx >= len(moves):
        st.info("No moves available")
        return
    
    move = moves[turn_idx]
    
    # Agent info
    agent_name = move.get('agent_name', 'Unknown')
    agent_type = move.get('agent_type', 'unknown')
    move_type = move.get('move_type', 'unknown')
    
    # Agent avatar and info
    st.markdown(f"""
    <div style="background-color: #1e1e1e; padding: 10px; border-radius: 10px; margin-bottom: 10px;">
        <h4 style="color: #00ff00; margin: 0;">🤖 {agent_name}</h4>
        <p style="color: #cccccc; margin: 5px 0;">Type: {agent_type} | Move: {move_type}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Response text
    response = move.get('response', 'No response available')
    st.markdown(f"""
    <div style="background-color: #2d2d2d; padding: 15px; border-radius: 10px; border-left: 4px solid #00ff00;">
        <p style="color: #ffffff; margin: 0; line-height: 1.6;">{response}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Stats
    efficiency = move.get('efficiency', 0)
    transcendence = move.get('transcendence', 0)
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Efficiency", f"{efficiency:.3f}")
    with col2:
        st.metric("Transcendence", f"{transcendence:.3f}")


def render_chinese_column(moves: List[Dict[str, Any]], turn_idx: int):
    """Render Chinese translation column"""
    if turn_idx >= len(moves):
        st.info("No moves available")
        return
    
    move = moves[turn_idx]
    
    # Agent info (same as English)
    agent_name = move.get('agent_name', 'Unknown')
    agent_type = move.get('agent_type', 'unknown')
    move_type = move.get('move_type', 'unknown')
    
    st.markdown(f"""
    <div style="background-color: #1e1e1e; padding: 10px; border-radius: 10px; margin-bottom: 10px;">
        <h4 style="color: #ff6b35; margin: 0;">🤖 {agent_name}</h4>
        <p style="color: #cccccc; margin: 5px 0;">类型: {agent_type} | 动作: {move_type}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Chinese translation
    response = move.get('response', 'No response available')
    chinese_response = translate_to_chinese(response)
    
    st.markdown(f"""
    <div style="background-color: #2d2d2d; padding: 15px; border-radius: 10px; border-left: 4px solid #ff6b35;">
        <p style="color: #ffffff; margin: 0; line-height: 1.6;">{chinese_response}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Original English (collapsible)
    with st.expander("📝 Original English"):
        st.text(response)


def render_transcendent_column(moves: List[Dict[str, Any]], turn_idx: int):
    """Render transcendent protocol column"""
    if turn_idx >= len(moves):
        st.info("No moves available")
        return
    
    move = moves[turn_idx]
    
    # Protocol info
    protocol = move.get('protocol', 'human_language')
    
    st.markdown(f"""
    <div style="background-color: #1e1e1e; padding: 10px; border-radius: 10px; margin-bottom: 10px;">
        <h4 style="color: #9d4edd; margin: 0;">🌟 Protocol: {protocol}</h4>
    </div>
    """, unsafe_allow_html=True)
    
    if protocol == 'transcendent':
        # Show transcendent data
        transcendent_data = move.get('transcendent_data', {})
        
        if transcendent_data:
            # Semantic vectors
            semantic = transcendent_data.get('semantic_vectors', [])
            if semantic:
                st.write("🧠 **Semantic Vectors:**")
                st.code(f"Dimensions: {len(semantic)}")
                st.code(f"Sample: {semantic[:5]}...")
            
            # Quantum states
            quantum = transcendent_data.get('quantum_states', [])
            if quantum:
                st.write("⚛️ **Quantum States:**")
                st.code(f"Dimensions: {len(quantum)}")
                st.code(f"Sample: {quantum[:5]}...")
            
            # Sonic patterns
            sonic = transcendent_data.get('sonic_patterns', [])
            if sonic:
                st.write("🎵 **Sonic Patterns:**")
                st.code(f"Frequencies: {sonic}")
        
        # Transcendence level
        transcendence = move.get('transcendence', 0)
        if transcendence > 0.8:
            st.success(f"🌟 Supreme Transcendence: {transcendence:.3f}")
        elif transcendence > 0.6:
            st.info(f"🌟 High Transcendence: {transcendence:.3f}")
        else:
            st.warning(f"🌟 Moderate Transcendence: {transcendence:.3f}")
    
    else:
        st.info("Using human language protocol")
        st.code("No transcendent data available")


def translate_to_chinese(text: str) -> str:
    """Simple translation to Chinese (placeholder)"""
    # This is a basic placeholder - in a real implementation,
    # you would use DeepSeek R1 or another translation service
    
    translations = {
        "analytical": "分析性",
        "transcendental": "先验性", 
        "existential": "存在性",
        "pragmatic": "实用主义",
        "scientific": "科学性",
        "mystical": "神秘主义",
        "skeptical": "怀疑主义",
        "idealistic": "理想主义",
        "nihilistic": "虚无主义",
        "holistic": "整体主义",
        "consciousness": "意识",
        "artificial intelligence": "人工智能",
        "self-consciousness": "自我意识",
        "free will": "自由意志",
        "meaning of life": "生命的意义",
        "reality": "现实",
        "metaphysics": "形而上学",
        "ethics": "伦理学",
        "morality": "道德"
    }
    
    # Simple word replacement
    chinese_text = text
    for eng, chi in translations.items():
        chinese_text = chinese_text.replace(eng, chi)
    
    # If no translations found, return original with note
    if chinese_text == text:
        chinese_text = f"[中文翻译: {text}]"
    
    return chinese_text


def render_debate_summary(debate_data: Dict[str, Any]):
    """Render debate summary information"""
    if not debate_data:
        return
    
    st.subheader("📊 Debate Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_moves = len(debate_data.get('moves', []))
        st.metric("Total Moves", total_moves)
    
    with col2:
        participants = len(set(move.get('agent_name', '') for move in debate_data.get('moves', [])))
        st.metric("Participants", participants)
    
    with col3:
        avg_transcendence = sum(move.get('transcendence', 0) for move in debate_data.get('moves', [])) / max(total_moves, 1)
        st.metric("Avg Transcendence", f"{avg_transcendence:.3f}")
    
    with col4:
        winner = debate_data.get('winner', 'Unknown')
        st.metric("Winner", winner)
    
    # Topic information
    topic = debate_data.get('topic', 'Unknown topic')
    category = debate_data.get('category', 'Unknown category')
    difficulty = debate_data.get('difficulty', 0)
    
    st.write(f"**Topic:** {topic}")
    st.write(f"**Category:** {category}")
    st.write(f"**Difficulty:** {difficulty}/10")


def render_download_buttons(debate_data: Dict[str, Any]):
    """Render download buttons for debate data"""
    st.subheader("💾 Download Options")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📄 Download JSON"):
            json_str = json.dumps(debate_data, indent=2, ensure_ascii=False)
            st.download_button(
                label="Download Debate JSON",
                data=json_str,
                file_name=f"debate_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
    
    with col2:
        if st.button("📝 Download Transcript"):
            transcript = generate_transcript(debate_data)
            st.download_button(
                label="Download Bilingual Transcript",
                data=transcript,
                file_name=f"transcript_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain"
            )
    
    with col3:
        if st.button("🌟 Download Transcendent Trace"):
            trace = generate_transcendent_trace(debate_data)
            st.download_button(
                label="Download Transcendent Trace",
                data=trace,
                file_name=f"transcendent_trace_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )


def generate_transcript(debate_data: Dict[str, Any]) -> str:
    """Generate bilingual transcript"""
    transcript = f"DEBATE TRANSCRIPT\n"
    transcript += f"Topic: {debate_data.get('topic', 'Unknown')}\n"
    transcript += f"Category: {debate_data.get('category', 'Unknown')}\n"
    transcript += f"Difficulty: {debate_data.get('difficulty', 0)}/10\n\n"
    
    for i, move in enumerate(debate_data.get('moves', [])):
        agent_name = move.get('agent_name', 'Unknown')
        response = move.get('response', 'No response')
        chinese_response = translate_to_chinese(response)
        
        transcript += f"Move {i+1}: {agent_name}\n"
        transcript += f"English: {response}\n"
        transcript += f"中文: {chinese_response}\n"
        transcript += f"Transcendence: {move.get('transcendence', 0):.3f}\n\n"
    
    return transcript


def generate_transcendent_trace(debate_data: Dict[str, Any]) -> str:
    """Generate transcendent protocol trace"""
    trace = {
        "debate_info": {
            "topic": debate_data.get('topic', 'Unknown'),
            "category": debate_data.get('category', 'Unknown'),
            "difficulty": debate_data.get('difficulty', 0)
        },
        "transcendent_moves": []
    }
    
    for move in debate_data.get('moves', []):
        if move.get('protocol') == 'transcendent':
            trace["transcendent_moves"].append({
                "agent": move.get('agent_name', 'Unknown'),
                "transcendent_data": move.get('transcendent_data', {}),
                "transcendence": move.get('transcendence', 0),
                "efficiency": move.get('efficiency', 0)
            })
    
    return json.dumps(trace, indent=2, ensure_ascii=False)
