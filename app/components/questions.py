"""
Questions tab component
"""
import streamlit as st
from typing import List, Dict, Any
import pandas as pd


def render_question_list(questions: List[Dict[str, Any]]) -> str:
    """Render scrollable question list with selection"""
    st.subheader("📋 Philosophical Questions")
    
    # Search and filter
    col1, col2 = st.columns([3, 1])
    
    with col1:
        search_term = st.text_input("🔍 Search questions:", placeholder="Type to filter...")
    
    with col2:
        category_filter = st.selectbox(
            "Category:",
            ["All"] + list(set(q.get("category", "unknown") for q in questions))
        )
    
    # Filter questions
    filtered_questions = questions
    if search_term:
        filtered_questions = [q for q in filtered_questions 
                            if search_term.lower() in q.get("text", "").lower() 
                            or search_term.lower() in q.get("text_en", "").lower()]
    
    if category_filter != "All":
        filtered_questions = [q for q in filtered_questions 
                            if q.get("category", "unknown") == category_filter]
    
    # Display questions
    if not filtered_questions:
        st.warning("No questions found matching your criteria.")
        return None
    
    # Create selection interface
    selected_question = None
    
    for i, question in enumerate(filtered_questions):
        with st.expander(f"❓ {question.get('text_en', question.get('text', 'Unknown'))[:60]}...", expanded=False):
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.write(f"**English:** {question.get('text_en', 'N/A')}")
                st.write(f"**中文:** {question.get('text', 'N/A')}")
            
            with col2:
                difficulty = question.get('difficulty', 0)
                st.metric("Difficulty", f"{difficulty}/10")
                
                transcendence = question.get('transcendence_potential', 0)
                st.metric("Transcendence", f"{transcendence:.2f}")
            
            with col3:
                st.write(f"**Category:** {question.get('category', 'unknown')}")
                st.write(f"**ID:** {question.get('id', 'unknown')}")
                
                if st.button(f"Select", key=f"select_{i}"):
                    selected_question = question
    
    return selected_question


def render_question_metadata(question: Dict[str, Any]):
    """Render detailed question metadata"""
    if not question:
        st.info("Select a question to view details")
        return
    
    st.subheader("📊 Question Details")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Difficulty", f"{question.get('difficulty', 0)}/10")
    
    with col2:
        st.metric("Transcendence Potential", f"{question.get('transcendence_potential', 0):.2f}")
    
    with col3:
        st.metric("Category", question.get('category', 'unknown'))
    
    with col4:
        st.metric("Question ID", question.get('id', 'unknown'))
    
    # Full text display
    st.subheader("📝 Full Question Text")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**English:**")
        st.info(question.get('text_en', 'N/A'))
    
    with col2:
        st.write("**中文:**")
        st.info(question.get('text', 'N/A'))
    
    # Action buttons
    st.subheader("🎯 Actions")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🎭 Send to Debate Viewer", type="primary"):
            st.session_state.selected_question_for_debate = question
            st.success("Question sent to Debate Viewer!")
    
    with col2:
        if st.button("🚀 Start New Debate"):
            st.session_state.new_debate_question = question
            st.success("Ready to start new debate!")
    
    with col3:
        if st.button("📊 Analyze Question"):
            st.session_state.analyze_question = question
            st.success("Question queued for analysis!")


def render_question_analytics(questions: List[Dict[str, Any]]):
    """Render question analytics"""
    if not questions:
        return
    
    st.subheader("📈 Question Analytics")
    
    # Create DataFrame for analysis
    df = pd.DataFrame(questions)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Difficulty distribution
        st.write("**Difficulty Distribution:**")
        difficulty_counts = df['difficulty'].value_counts().sort_index()
        st.bar_chart(difficulty_counts)
    
    with col2:
        # Category distribution
        st.write("**Category Distribution:**")
        category_counts = df['category'].value_counts()
        st.bar_chart(category_counts)
    
    # Transcendence potential analysis
    st.write("**Transcendence Potential Analysis:**")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        avg_transcendence = df['transcendence_potential'].mean()
        st.metric("Average Transcendence", f"{avg_transcendence:.3f}")
    
    with col2:
        max_transcendence = df['transcendence_potential'].max()
        st.metric("Maximum Transcendence", f"{max_transcendence:.3f}")
    
    with col3:
        min_transcendence = df['transcendence_potential'].min()
        st.metric("Minimum Transcendence", f"{min_transcendence:.3f}")
    
    # Top questions by transcendence potential
    st.write("**Top Questions by Transcendence Potential:**")
    top_questions = df.nlargest(5, 'transcendence_potential')[['text_en', 'transcendence_potential', 'difficulty']]
    st.dataframe(top_questions, use_container_width=True)
