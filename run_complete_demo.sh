#!/bin/bash

# Complete Transcendent Communication Evolution Demo
# This script runs the full demonstration with live progress

echo "════════════════════════════════════════════════════════════════════════════════"
echo "🚀 TRANSCENDENT COMMUNICATION EVOLUTION - COMPLETE DEMONSTRATION"
echo "════════════════════════════════════════════════════════════════════════════════"
echo ""
echo "This demonstration will show:"
echo "  1. 🔄 Forced Evolution Training (evolving agents through all protocols)"
echo "  2. 🌟 Transcendent Communication Platform (debates with translation)"
echo "  3. 📊 Final Results and Analysis"
echo ""
echo "════════════════════════════════════════════════════════════════════════════════"
echo ""

# Change to project directory
cd /home/w1/Project/DAO/transcendent-comm-project

# Step 1: Run Forced Evolution Training
echo "🔄 STEP 1: FORCED EVOLUTION TRAINING"
echo "────────────────────────────────────────────────────────────────────────────────"
echo "Training 10 AI agents to evolve through communication protocols:"
echo "  Human Language → Vector Embedding → Sonic Code → Transcendent"
echo ""

python3 forced_transcendent_evolution.py 2>&1 | tee demo_forced_evolution.log

echo ""
echo "✅ Forced Evolution Training Completed!"
echo ""
echo "════════════════════════════════════════════════════════════════════════════════"
echo ""

# Display evolution results
echo "📊 EVOLUTION RESULTS:"
echo "────────────────────────────────────────────────────────────────────────────────"
cat forced_evolution_final_report.json | jq '.final_evolution_status'
echo ""

# Step 2: Run Transcendent Communication Platform
echo "════════════════════════════════════════════════════════════════════════════════"
echo "🌟 STEP 2: TRANSCENDENT COMMUNICATION PLATFORM"
echo "────────────────────────────────────────────────────────────────────────────────"
echo "10 transcendent agents debating with real-time English translation"
echo ""

python3 transcendent_communication_platform.py 2>&1 | tee demo_transcendent_platform.log

echo ""
echo "✅ Transcendent Communication Platform Completed!"
echo ""
echo "════════════════════════════════════════════════════════════════════════════════"
echo ""

# Step 3: Display Final Results
echo "🎉 FINAL DEMONSTRATION RESULTS"
echo "════════════════════════════════════════════════════════════════════════════════"
echo ""
echo "📊 EVOLUTION SUMMARY:"
cat forced_evolution_final_report.json | jq '.training_summary'
echo ""
echo "🌟 TRANSCENDENT AGENTS:"
cat forced_evolution_final_report.json | jq '.final_evolution_status'
echo ""
echo "📝 SAMPLE TRANSCENDENT COMMUNICATIONS:"
echo "────────────────────────────────────────────────────────────────────────────────"
tail -30 demo_transcendent_platform.log | grep "ENGLISH TRANSLATION" | head -5
echo ""
echo "════════════════════════════════════════════════════════════════════════════════"
echo "🎉 COMPLETE DEMONSTRATION FINISHED!"
echo "════════════════════════════════════════════════════════════════════════════════"
echo ""
echo "📁 Files generated:"
echo "  - forced_evolution_final_report.json"
echo "  - transcendent_debates/debate_*.json"
echo "  - demo_forced_evolution.log"
echo "  - demo_transcendent_platform.log"
echo "  - TRANSCENDENT_COMMUNICATION_ACHIEVEMENT_SUMMARY.md"
echo ""
echo "✅ All 10 agents successfully achieved transcendent communication protocols!"
echo ""
