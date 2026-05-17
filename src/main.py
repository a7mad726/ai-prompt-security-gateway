"""
AI Prompt Security Gateway - Main FastAPI Application
Entry point for the security middleware API
"""

from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env file

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime

from src.models.schemas import (
    AnalyzeRequest, AnalyzeResponse, MetricsResponse,
    HealthResponse, DecisionDetails
)
from src.core.rules_engine import RulesEngine
from src.core.ai_analyzer import AIAnalyzer
from src.core.decision_engine import DecisionEngine
from src.core.llm_adapter import LLMAdapter, SecurityAnalysisLLM

# Initialize FastAPI app
app = FastAPI(
    title="AI Prompt Security Gateway",
    description="Security middleware for detecting and preventing prompt injection attacks",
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

# Initialize core components with IBM watsonx.ai
rules_engine = RulesEngine()
llm_adapter = LLMAdapter()
security_llm = SecurityAnalysisLLM()
ai_analyzer = AIAnalyzer(llm_client=security_llm)
decision_engine = DecisionEngine()


@app.get("/", response_model=dict)
async def root():
    """Root endpoint"""
    return {
        "message": "AI Prompt Security Gateway",
        "version": "1.0.0",
        "provider": "IBM watsonx.ai",
        "endpoints": {
            "analyze": "/api/analyze",
            "metrics": "/api/metrics",
            "health": "/api/health"
        }
    }


@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        provider=llm_adapter.provider,
        components={
            "rules_engine": "operational",
            "ai_analyzer": "operational",
            "decision_engine": "operational",
            "llm_adapter": "operational"
        }
    )


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze_prompt(request: AnalyzeRequest):
    """
    Main endpoint: Analyze a prompt for security threats.
    
    Flow:
    1. Rules Engine detects signals (no decision)
    2. AI Analyzer makes risk assessment
    3. Decision Engine routes based on risk
    4. LLM called only if safe/sanitized
    """
    try:
        # Step 1: Rules Engine - Signal Detection
        rule_signals = rules_engine.analyze(request.prompt)
        
        # Step 2: AI Analysis - Risk Assessment
        ai_analysis = ai_analyzer.analyze(request.prompt, rule_signals)
        
        # Step 3: Decision Engine - Routing
        decision = decision_engine.decide(ai_analysis, request.prompt)
        
        # Step 4: Execute decision
        llm_response = None
        if decision['should_call_llm']:
            # Call IBM watsonx.ai with safe/sanitized prompt
            llm_response = llm_adapter.complete(
                prompt=decision['prompt_to_forward'],
                temperature=0.7,
                max_tokens=500
            )
        else:
            # Blocked - use security message
            llm_response = decision['user_message']
        
        # Build response
        return AnalyzeResponse(
            status="success",
            action=decision['action'],
            risk_analysis=DecisionDetails(**decision['details']),
            llm_response=llm_response,
            warning=decision.get('warning'),
            timestamp=datetime.utcnow().isoformat() + "Z"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@app.get("/api/metrics", response_model=MetricsResponse)
async def get_metrics():
    """Get security metrics and statistics"""
    stats = decision_engine.get_statistics()
    
    # Count attack types
    attack_types_count = {}
    for decision in decision_engine.decision_log:
        if 'details' in decision and 'attack_types' in decision['details']:
            for attack_type in decision['details']['attack_types']:
                attack_types_count[attack_type] = attack_types_count.get(attack_type, 0) + 1
    
    return MetricsResponse(
        total_requests=stats['total_requests'],
        blocked=stats['blocked'],
        sanitized=stats['sanitized'],
        allowed=stats['allowed'],
        block_rate=stats['block_rate'],
        attack_types_detected=attack_types_count
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

# Made with Bob
