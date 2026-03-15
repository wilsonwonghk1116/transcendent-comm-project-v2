"""
Translation utilities for English/Chinese
"""
from typing import Dict, str


def to_chinese(text: str) -> str:
    """Translate English text to Chinese"""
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
    
    chinese_text = text
    for eng, chi in translations.items():
        chinese_text = chinese_text.replace(eng, chi)
    
    if chinese_text == text:
        chinese_text = f"[中文翻译: {text}]"
    
    return chinese_text


def to_english(text: str) -> str:
    """Translate Chinese text to English"""
    translations = {
        "分析性": "analytical",
        "先验性": "transcendental",
        "存在性": "existential", 
        "实用主义": "pragmatic",
        "科学性": "scientific",
        "神秘主义": "mystical",
        "怀疑主义": "skeptical",
        "理想主义": "idealistic",
        "虚无主义": "nihilistic",
        "整体主义": "holistic",
        "意识": "consciousness",
        "人工智能": "artificial intelligence",
        "自我意识": "self-consciousness",
        "自由意志": "free will",
        "生命的意义": "meaning of life",
        "现实": "reality",
        "形而上学": "metaphysics",
        "伦理学": "ethics",
        "道德": "morality"
    }
    
    english_text = text
    for chi, eng in translations.items():
        english_text = english_text.replace(chi, eng)
    
    if english_text == text:
        english_text = f"[English translation: {text}]"
    
    return english_text
