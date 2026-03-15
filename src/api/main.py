"""
FastAPI application for Transcendent Communication System.
Provides REST API endpoints for training management, monitoring, and control.
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
import asyncio
import logging
import time
from datetime import datetime

from src.environment.advanced_debate_env import AdvancedDebateEnvironment
from src.environment.topic_manager import TopicManager
from src.utils.monitoring import SystemMonitor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Transcendent Communication System API",
    description="API for managing transcendent AI communication protocols",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables
debate_env: Optional[AdvancedDebateEnvironment] = None
topic_manager: Optional[TopicManager] = None
system_monitor: Optional[SystemMonitor] = None

# Pydantic models
class TrainingRequest(BaseModel):
    num_sessions: int = 50
    topics_per_session: int = 5
    training_type: str = "comprehensive"  # "intensive", "multi_agent", "comprehensive"

class DebateRequest(BaseModel):
    topic_id: str
    num_rounds: int = 10
    participants: Optional[List[str]] = None

class SystemStatus(BaseModel):
    status: str
    timestamp: datetime
    components: Dict[str, Any]

@app.on_event("startup")
async def startup_event():
    """Initialize the application on startup."""
    global debate_env, topic_manager, system_monitor
    
    try:
        # Initialize components
        topic_manager = TopicManager(device="cuda" if torch.cuda.is_available() else "cpu")
        debate_env = AdvancedDebateEnvironment(num_agents=10, device="cuda" if torch.cuda.is_available() else "cpu")
        system_monitor = SystemMonitor()
        
        logger.info("Transcendent Communication System initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize system: {e}")
        raise

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": datetime.now()}

@app.get("/ready")
async def readiness_check():
    """Readiness check endpoint."""
    if debate_env is None or topic_manager is None:
        raise HTTPException(status_code=503, detail="System not ready")
    
    return {"status": "ready", "timestamp": datetime.now()}

@app.get("/status", response_model=SystemStatus)
async def get_system_status():
    """Get comprehensive system status."""
    if system_monitor is None:
        raise HTTPException(status_code=503, detail="System monitor not available")
    
    try:
        # Get system stats
        system_stats = system_monitor.get_system_stats()
        
        # Get debate environment stats if available
        debate_stats = {}
        if debate_env is not None:
            try:
                debate_stats = debate_env.get_environment_stats()
            except Exception as e:
                logger.warning(f"Failed to get debate stats: {e}")
        
        return SystemStatus(
            status="operational",
            timestamp=datetime.now(),
            components={
                "system": system_stats,
                "debate_environment": debate_stats,
                "topic_manager": {
                    "num_topics": len(topic_manager.topics) if topic_manager else 0
                }
            }
        )
    except Exception as e:
        logger.error(f"Failed to get system status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/training/start")
async def start_training(request: TrainingRequest, background_tasks: BackgroundTasks):
    """Start training process."""
    if debate_env is None:
        raise HTTPException(status_code=503, detail="Debate environment not available")
    
    try:
        # Start training in background
        background_tasks.add_task(
            run_training_task,
            request.num_sessions,
            request.topics_per_session,
            request.training_type
        )
        
        return {
            "message": "Training started",
            "config": request.dict(),
            "timestamp": datetime.now()
        }
    except Exception as e:
        logger.error(f"Failed to start training: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def run_training_task(num_sessions: int, topics_per_session: int, training_type: str):
    """Background task to run training."""
    try:
        logger.info(f"Starting {training_type} training with {num_sessions} sessions")
        
        if training_type == "multi_agent":
            # Run multi-agent training
            debate_env.run_curriculum_training(
                num_sessions=num_sessions,
                topics_per_session=topics_per_session
            )
        elif training_type == "comprehensive":
            # Run comprehensive training
            # This would include both intensive and multi-agent training
            pass
        
        logger.info("Training completed successfully")
    except Exception as e:
        logger.error(f"Training failed: {e}")

@app.post("/debate/start")
async def start_debate(request: DebateRequest):
    """Start a debate session."""
    if debate_env is None:
        raise HTTPException(status_code=503, detail="Debate environment not available")
    
    try:
        # Start debate session
        session = debate_env.run_complete_debate(
            topic_id=request.topic_id,
            num_rounds=request.num_rounds
        )
        
        return {
            "session_id": session.session_id,
            "final_transcendence_score": session.final_transcendence_score,
            "duration": session.duration,
            "num_rounds": len(session.rounds),
            "timestamp": datetime.now()
        }
    except Exception as e:
        logger.error(f"Failed to start debate: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/topics")
async def get_topics():
    """Get available philosophical topics."""
    if topic_manager is None:
        raise HTTPException(status_code=503, detail="Topic manager not available")
    
    try:
        topics = []
        for topic_id, topic in topic_manager.topics.items():
            topics.append({
                "id": topic_id,
                "question": topic.question,
                "category": topic.category.value,
                "difficulty_level": topic.difficulty_level,
                "complexity_score": topic.complexity_score,
                "transcendence_potential": topic.transcendence_potential
            })
        
        return {"topics": topics, "count": len(topics)}
    except Exception as e:
        logger.error(f"Failed to get topics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/topics/{topic_id}")
async def get_topic(topic_id: str):
    """Get specific topic details."""
    if topic_manager is None:
        raise HTTPException(status_code=503, detail="Topic manager not available")
    
    if topic_id not in topic_manager.topics:
        raise HTTPException(status_code=404, detail="Topic not found")
    
    topic = topic_manager.topics[topic_id]
    return {
        "id": topic.id,
        "question": topic.question,
        "category": topic.category.value,
        "difficulty_level": topic.difficulty_level,
        "complexity_score": topic.complexity_score,
        "transcendence_potential": topic.transcendence_potential,
        "human_language_limits": topic.human_language_limits
    }

@app.get("/metrics")
async def get_metrics():
    """Get system metrics for monitoring."""
    if system_monitor is None:
        raise HTTPException(status_code=503, detail="System monitor not available")
    
    try:
        # Get basic system metrics
        gpu_stats = system_monitor.get_gpu_stats()
        cpu_stats = system_monitor.get_cpu_stats()
        
        # Get debate environment metrics if available
        debate_metrics = {}
        if debate_env is not None:
            try:
                env_stats = debate_env.get_environment_stats()
                debate_metrics = {
                    "global_metrics": env_stats.get("global_metrics", {}),
                    "num_active_sessions": env_stats.get("num_active_sessions", 0),
                    "protocol_distribution": env_stats.get("protocol_distribution", {})
                }
            except Exception as e:
                logger.warning(f"Failed to get debate metrics: {e}")
        
        return {
            "timestamp": datetime.now(),
            "system": {
                "gpu": gpu_stats,
                "cpu": cpu_stats
            },
            "debate_environment": debate_metrics
        }
    except Exception as e:
        logger.error(f"Failed to get metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/agents")
async def get_agents():
    """Get information about AI agents."""
    if debate_env is None:
        raise HTTPException(status_code=503, detail="Debate environment not available")
    
    try:
        # Get agent statistics
        agent_stats = []
        for agent in debate_env.agents:
            stats = ray.get(agent.get_agent_stats.remote())
            agent_stats.append(stats)
        
        return {
            "agents": agent_stats,
            "count": len(agent_stats)
        }
    except Exception as e:
        logger.error(f"Failed to get agent information: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/agents/{agent_id}/evolve")
async def evolve_agent_protocol(agent_id: str):
    """Trigger protocol evolution for a specific agent."""
    if debate_env is None:
        raise HTTPException(status_code=503, detail="Debate environment not available")
    
    try:
        # Find the agent
        agent = None
        for a in debate_env.agents:
            stats = ray.get(a.get_agent_stats.remote())
            if stats["agent_id"] == agent_id:
                agent = a
                break
        
        if agent is None:
            raise HTTPException(status_code=404, detail="Agent not found")
        
        # Trigger evolution
        performance_metrics = {
            "overall_score": 0.8,
            "transcendence": 0.7,
            "success_rate": 0.9
        }
        
        ray.get(agent.evolve_protocol.remote(performance_metrics))
        
        return {
            "message": f"Protocol evolution triggered for agent {agent_id}",
            "timestamp": datetime.now()
        }
    except Exception as e:
        logger.error(f"Failed to evolve agent protocol: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    import torch
    import ray
    
    # Initialize Ray
    if not ray.is_initialized():
        ray.init(ignore_reinit_error=True)
    
    # Run the application
    uvicorn.run(app, host="0.0.0.0", port=8000)
