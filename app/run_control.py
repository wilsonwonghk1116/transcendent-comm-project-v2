"""
Safe shell runners for demos
"""
import subprocess
import os
import time
from typing import Dict, Any, Optional


def run_transparent_training() -> Dict[str, Any]:
    """Run transparent training safely"""
    try:
        cmd = ["python3", "transparent_debate_training.py"]
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        return {"success": True, "process": process, "name": "Transparent Training"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def run_forced_evolution() -> Dict[str, Any]:
    """Run forced evolution safely"""
    try:
        cmd = ["python3", "forced_transcendent_evolution.py"]
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        return {"success": True, "process": process, "name": "Forced Evolution"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def run_platform() -> Dict[str, Any]:
    """Run transcendent platform safely"""
    try:
        cmd = ["python3", "transcendent_communication_platform.py"]
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        return {"success": True, "process": process, "name": "Transcendent Platform"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def run_chinese_demo() -> Dict[str, Any]:
    """Run Chinese philosophy debate demo safely"""
    try:
        cmd = ["python3", "chinese_philosophy_debate.py"]
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        return {"success": True, "process": process, "name": "Chinese Philosophy Debate"}
    except Exception as e:
        return {"success": False, "error": str(e)}
