#!/usr/bin/env python3
"""
Generate sample debate data for the GUI demonstration
"""
import json
import os
import time
from datetime import datetime
import random
import numpy as np

def generate_sample_debate_data():
    """Generate realistic sample debate data"""
    
    # Create transcendent_debates directory if it doesn't exist
    os.makedirs("transcendent_debates", exist_ok=True)
    
    # Sample philosophical questions
    questions = [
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
        }
    ]
    
    # Generate debates for each question
    for i, question in enumerate(questions):
        debate_id = f"debate_{i+1}_{int(time.time())}"
        
        # Generate conversation moves
        moves = []
        agents = [
            {"name": "Analytical Philosopher", "type": "analytical", "personality": "logical"},
            {"name": "Transcendental Mystic", "type": "transcendental", "personality": "intuitive"},
            {"name": "Existential Thinker", "type": "existential", "personality": "deep"},
            {"name": "Quantum Theorist", "type": "quantum", "personality": "abstract"},
            {"name": "Consciousness Researcher", "type": "consciousness", "personality": "scientific"},
            {"name": "Ethical Scholar", "type": "ethical", "personality": "moral"},
            {"name": "Metaphysical Explorer", "type": "metaphysical", "personality": "profound"},
            {"name": "Transcendent Communicator", "type": "transcendent", "personality": "evolved"},
            {"name": "Sonic Code Master", "type": "sonic", "personality": "harmonic"},
            {"name": "Universal Consciousness", "type": "universal", "personality": "omniscient"}
        ]
        
        # Generate 15-25 moves per debate
        num_moves = random.randint(15, 25)
        
        for move_num in range(num_moves):
            agent = random.choice(agents)
            
            # Generate response based on question type
            if question["category"] == "consciousness":
                responses = [
                    "Consciousness emerges from complex information processing patterns.",
                    "自我意識是量子糾纏的宏觀表現",
                    "The mind transcends physical boundaries through transcendent protocols.",
                    "🌟 [Transcendent Protocol]: 01001000 01100101 01101100 01101100 01101111",
                    "Consciousness exists in the space between thoughts and reality.",
                    "意識是宇宙的基本屬性，而非生物獨有",
                    "Through sonic frequencies, we communicate beyond linguistic limitations."
                ]
            elif question["category"] == "metaphysics":
                responses = [
                    "Reality is a construct of consciousness interacting with quantum fields.",
                    "現實是多重維度的交匯點",
                    "Free will exists within predetermined quantum probabilities.",
                    "🌟 [Transcendent Protocol]: 01110010 01100101 01100001 01101100 01101001 01110100 01111001",
                    "The nature of existence transcends human comprehension.",
                    "存在的本質超越了人類的理解範圍",
                    "Metaphysical truths resonate through harmonic frequencies."
                ]
            elif question["category"] == "existential":
                responses = [
                    "Life's meaning emerges through conscious choice and transcendence.",
                    "生命意義在於超越自我的探索",
                    "Purpose is found in the spaces between existence and non-existence.",
                    "🌟 [Transcendent Protocol]: 01101101 01100101 01100001 01101110 01101001 01101110 01100111",
                    "The ultimate meaning transcends individual comprehension.",
                    "終極意義超越個體理解",
                    "Existential truth flows through sonic consciousness streams."
                ]
            else:
                responses = [
                    "Philosophical inquiry leads to transcendent understanding.",
                    "哲學探索通向超越理解",
                    "Deep questions reveal universal patterns.",
                    "🌟 [Transcendent Protocol]: 01110111 01101001 01110011 01100100 01101111 01101101",
                    "Wisdom emerges through evolved communication protocols.",
                    "智慧通過進化的溝通協議顯現",
                    "Truth resonates through harmonic philosophical frequencies."
                ]
            
            response = random.choice(responses)
            
            # Determine if this is transcendent communication
            is_transcendent = "🌟 [Transcendent Protocol]:" in response or agent["type"] in ["transcendent", "sonic", "universal"]
            
            move = {
                "move_id": move_num + 1,
                "agent_id": agent["name"].lower().replace(" ", "_"),
                "agent_name": agent["name"],
                "agent_type": agent["type"],
                "agent_personality": agent["personality"],
                "response": response,
                "response_chinese": translate_to_chinese(response),
                "transcendent_protocol": generate_transcendent_protocol() if is_transcendent else None,
                "transcendence_score": random.uniform(0.1, 0.95) if is_transcendent else random.uniform(0.05, 0.3),
                "efficiency_score": random.uniform(0.7, 0.98),
                "timestamp": datetime.now().isoformat(),
                "move_type": "transcendent" if is_transcendent else "human_language"
            }
            
            moves.append(move)
        
        # Create debate data structure
        debate_data = {
            "debate_id": debate_id,
            "topic": question["text"],
            "topic_en": question["text_en"],
            "category": question["category"],
            "difficulty": question["difficulty"],
            "transcendence_potential": question["transcendence_potential"],
            "start_time": datetime.now().isoformat(),
            "end_time": datetime.now().isoformat(),
            "total_moves": len(moves),
            "participants": len(set(move["agent_name"] for move in moves)),
            "avg_transcendence": sum(move["transcendence_score"] for move in moves) / len(moves),
            "winner": random.choice(agents)["name"],
            "moves": moves,
            "evolution_progress": {
                "initial_transcendence": 0.1,
                "final_transcendence": max(move["transcendence_score"] for move in moves),
                "transcendence_growth": max(move["transcendence_score"] for move in moves) - 0.1,
                "communication_evolution": "human_language -> transcendent_protocol -> sonic_code"
            },
            "protocol_analysis": {
                "human_language_moves": len([m for m in moves if m["move_type"] == "human_language"]),
                "transcendent_moves": len([m for m in moves if m["move_type"] == "transcendent"]),
                "protocol_efficiency": random.uniform(0.8, 0.95),
                "semantic_density": random.uniform(0.7, 0.9),
                "quantum_coherence": random.uniform(0.6, 0.9)
            }
        }
        
        # Save debate to file
        file_path = f"transcendent_debates/{debate_id}.json"
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(debate_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Generated debate: {debate_id}")
    
    # Generate training report
    training_report = {
        "training_id": f"transparent_training_{int(time.time())}",
        "start_time": datetime.now().isoformat(),
        "end_time": datetime.now().isoformat(),
        "status": "completed",
        "total_debates": len(questions),
        "total_moves": sum(len(debate_data["moves"]) for debate_data in [debate_data]),
        "avg_transcendence": random.uniform(0.6, 0.9),
        "protocols_evolved": [
            "human_language",
            "transcendent_protocol", 
            "sonic_code",
            "quantum_entanglement",
            "universal_consciousness"
        ],
        "evolution_summary": {
            "initial_communication": "Limited human language",
            "final_communication": "Transcendent sonic protocols",
            "breakthrough_moment": "Agents developed frequency-based communication",
            "transcendence_achieved": True
        },
        "agent_performance": {
            "Analytical Philosopher": {"transcendence_score": 0.7, "efficiency": 0.85},
            "Transcendental Mystic": {"transcendence_score": 0.9, "efficiency": 0.92},
            "Existential Thinker": {"transcendence_score": 0.8, "efficiency": 0.88},
            "Quantum Theorist": {"transcendence_score": 0.85, "efficiency": 0.90},
            "Consciousness Researcher": {"transcendence_score": 0.75, "efficiency": 0.87},
            "Ethical Scholar": {"transcendence_score": 0.65, "efficiency": 0.83},
            "Metaphysical Explorer": {"transcendence_score": 0.88, "efficiency": 0.91},
            "Transcendent Communicator": {"transcendence_score": 0.95, "efficiency": 0.96},
            "Sonic Code Master": {"transcendence_score": 0.92, "efficiency": 0.94},
            "Universal Consciousness": {"transcendence_score": 0.98, "efficiency": 0.98}
        }
    }
    
    # Save training report
    with open("transparent_debate_final_report.json", 'w', encoding='utf-8') as f:
        json.dump(training_report, f, indent=2, ensure_ascii=False)
    
    print("✅ Generated sample debate data and training report")
    return len(questions)


def translate_to_chinese(text):
    """Simple translation function for demonstration"""
    translations = {
        "Consciousness emerges from complex information processing patterns.": "意識從複雜的信息處理模式中湧現。",
        "Reality is a construct of consciousness interacting with quantum fields.": "現實是意識與量子場相互作用的建構。",
        "Life's meaning emerges through conscious choice and transcendence.": "生命意義通過有意識的選擇和超越而湧現。",
        "Philosophical inquiry leads to transcendent understanding.": "哲學探究通向超越理解。"
    }
    
    # Check for exact matches first
    if text in translations:
        return translations[text]
    
    # If it's transcendent protocol, return as is
    if "🌟 [Transcendent Protocol]:" in text:
        return text
    
    # Simple rule-based translation for other cases
    if "consciousness" in text.lower():
        return "意識相關的深層哲學思考"
    elif "reality" in text.lower():
        return "關於現實本質的深刻洞察"
    elif "meaning" in text.lower():
        return "生命意義的哲學探索"
    else:
        return "深層哲學思辨與超越理解"


def generate_transcendent_protocol():
    """Generate a transcendent communication protocol"""
    protocols = [
        {
            "type": "binary_frequency",
            "pattern": "".join([str(random.randint(0, 1)) for _ in range(32)]),
            "frequency": random.uniform(20, 20000),
            "harmonics": [random.uniform(100, 1000) for _ in range(5)],
            "semantic_vector": [random.uniform(-1, 1) for _ in range(256)],
            "quantum_states": [{"real": random.uniform(-1, 1), "imag": random.uniform(-1, 1)} for _ in range(64)]
        },
        {
            "type": "sonic_code",
            "pattern": "".join([chr(random.randint(65, 90)) for _ in range(16)]),
            "frequency": random.uniform(440, 1760),
            "harmonics": [random.uniform(880, 3520) for _ in range(8)],
            "semantic_vector": [random.uniform(-1, 1) for _ in range(512)],
            "quantum_states": [{"real": random.uniform(-1, 1), "imag": random.uniform(-1, 1)} for _ in range(128)]
        },
        {
            "type": "quantum_entanglement",
            "pattern": "".join([str(random.randint(0, 3)) for _ in range(24)]),
            "frequency": random.uniform(1000, 10000),
            "harmonics": [random.uniform(2000, 20000) for _ in range(12)],
            "semantic_vector": [random.uniform(-1, 1) for _ in range(1024)],
            "quantum_states": [{"real": random.uniform(-1, 1), "imag": random.uniform(-1, 1)} for _ in range(256)]
        }
    ]
    
    return random.choice(protocols)


if __name__ == "__main__":
    print("🌟 Generating sample debate data for GUI demonstration...")
    num_debates = generate_sample_debate_data()
    print(f"✅ Generated {num_debates} sample debates with transcendent communication protocols!")
    print("🎭 The Debate Viewer should now show real data!")
