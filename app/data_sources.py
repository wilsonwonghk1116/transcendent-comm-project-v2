"""
Data sources for loading debates, questions, and logs
"""
import json
import os
import glob
from typing import Dict, List, Any, Optional, Tuple
import pandas as pd
from datetime import datetime


def load_questions() -> List[Dict[str, Any]]:
    """Load philosophical questions from various sources"""
    questions = []
    
    # Curated philosophical questions
    curated_questions = [
        {
            "id": "consciousness_ai",
            "text": "人工智能會否在未來擁有自我意識？",
            "text_en": "Will artificial intelligence have self-consciousness in the future?",
            "category": "consciousness",
            "difficulty": 9,
            "transcendence_potential": 0.95
        },
        {
            "id": "free_will",
            "text": "自由意志是否真實存在？",
            "text_en": "Does free will truly exist?",
            "category": "metaphysics",
            "difficulty": 8,
            "transcendence_potential": 0.85
        },
        {
            "id": "meaning_life",
            "text": "生命的終極意義是什麼？",
            "text_en": "What is the ultimate meaning of life?",
            "category": "existential",
            "difficulty": 10,
            "transcendence_potential": 0.90
        },
        {
            "id": "reality_nature",
            "text": "現實的本質是什麼？",
            "text_en": "What is the nature of reality?",
            "category": "metaphysics",
            "difficulty": 9,
            "transcendence_potential": 0.88
        },
        {
            "id": "time_manipulation",
            "text": "如果時間操縱可能，如何設定倫理界限？",
            "text_en": "If time manipulation is possible, how to set ethical limits?",
            "category": "ethics_morality",
            "difficulty": 8,
            "transcendence_potential": 0.80
        },
        {
            "id": "metaphysics_purpose",
            "text": "形而上學的終極目的是什麼？",
            "text_en": "What is metaphysics' ultimate purpose?",
            "category": "metaphysics",
            "difficulty": 8,
            "transcendence_potential": 0.80
        }
    ]
    
    questions.extend(curated_questions)
    
    # Try to load from debate logs
    try:
        debate_files = glob.glob("transcendent_debates/*.json")
        for file_path in debate_files:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if 'topic' in data:
                    topic = data['topic']
                    questions.append({
                        "id": f"debate_{os.path.basename(file_path)}",
                        "text": topic,
                        "text_en": topic,  # Assume English if no translation
                        "category": data.get('category', 'unknown'),
                        "difficulty": data.get('difficulty', 5),
                        "transcendence_potential": data.get('transcendence_potential', 0.5),
                        "source": "debate_log"
                    })
    except Exception as e:
        print(f"Warning: Could not load questions from debate logs: {e}")
    
    return questions


def load_debates() -> Dict[str, Any]:
    """Load all debate data from JSON files"""
    debates = {}
    
    # Load from transcendent_debates directory
    try:
        debate_files = glob.glob("transcendent_debates/*.json")
        for file_path in debate_files:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                debate_id = os.path.basename(file_path).replace('.json', '')
                debates[debate_id] = data
    except Exception as e:
        print(f"Warning: Could not load debates: {e}")
    
    return debates


def load_forced_evolution() -> Dict[str, Any]:
    """Load forced evolution report"""
    try:
        with open("forced_evolution_final_report.json", 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except Exception as e:
        print(f"Warning: Could not load forced evolution report: {e}")
        return {}


def load_transparent_training() -> Dict[str, Any]:
    """Load transparent training report"""
    try:
        with open("transparent_debate_final_report.json", 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except Exception as e:
        print(f"Warning: Could not load transparent training report: {e}")
        return {}


def tail_logs(filepath: str, n_lines: int = 100) -> List[str]:
    """Get last n lines from a log file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            return lines[-n_lines:] if len(lines) > n_lines else lines
    except FileNotFoundError:
        return []
    except Exception as e:
        print(f"Warning: Could not read log file {filepath}: {e}")
        return []


def parse_log_conversations(log_lines: List[str]) -> List[Dict[str, Any]]:
    """Parse conversation data from log lines"""
    conversations = []
    current_conversation = None
    
    for line in log_lines:
        line = line.strip()
        
        # Look for agent responses
        if "💭" in line and "RESPONSE:" in line:
            # Extract agent info and response
            parts = line.split("💭")
            if len(parts) >= 2:
                agent_part = parts[0].strip()
                response_part = parts[1].strip()
                
                # Extract agent name and type
                agent_name = "unknown"
                agent_type = "unknown"
                if "(" in agent_part and ")" in agent_part:
                    start = agent_part.find("(")
                    end = agent_part.find(")")
                    if start != -1 and end != -1:
                        agent_type = agent_part[start+1:end]
                        agent_name = agent_part[:start].strip()
                
                # Extract response text
                response_text = response_part.replace("RESPONSE:", "").strip()
                
                conversations.append({
                    "agent_name": agent_name,
                    "agent_type": agent_type,
                    "response": response_text,
                    "timestamp": datetime.now().isoformat(),
                    "protocol": "human_language"  # Default
                })
        
        # Look for transcendent communication
        elif "🌟 Transcendent:" in line:
            if current_conversation:
                current_conversation["transcendent_data"] = line
        elif "📊 Efficiency:" in line and "🌟 Transcendence:" in line:
            if current_conversation:
                # Extract efficiency and transcendence scores
                parts = line.split("📊 Efficiency:")
                if len(parts) >= 2:
                    eff_part = parts[1].split("🌟 Transcendence:")
                    if len(eff_part) >= 2:
                        try:
                            efficiency = float(eff_part[0].strip())
                            transcendence = float(eff_part[1].strip())
                            current_conversation["efficiency"] = efficiency
                            current_conversation["transcendence"] = transcendence
                        except ValueError:
                            pass
    
    return conversations


def get_available_log_files() -> List[str]:
    """Get list of available log files"""
    log_patterns = [
        "*_output.log",
        "*_training.log",
        "*_debate.log",
        "*_evolution.log"
    ]
    
    log_files = []
    for pattern in log_patterns:
        log_files.extend(glob.glob(pattern))
    
    return log_files


def load_checkpoint_data() -> Dict[str, Any]:
    """Load checkpoint data from evolution checkpoints"""
    checkpoints = {}
    
    try:
        checkpoint_files = glob.glob("checkpoints/**/*.json", recursive=True)
        for file_path in checkpoint_files:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                checkpoint_id = os.path.basename(file_path).replace('.json', '')
                checkpoints[checkpoint_id] = data
    except Exception as e:
        print(f"Warning: Could not load checkpoints: {e}")
    
    return checkpoints
