# System Architecture

## Overview

The AI Prompt Security Gateway is a multi-layer security system designed to detect and prevent prompt injection attacks in real-time using IBM watsonx.ai.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Interface                          │
│                      (Streamlit Chat UI)                        │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Security Gateway API                         │
│                        (FastAPI)                                │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
                    ┌────────────────┐
                    │ User Prompt    │
                    └────────┬───────┘
                             │
                             ▼
        ┌────────────────────────────────────────┐
        │     LAYER 1: Rules Engine              │
        │     (Signal Detection)                 │
        │  • Pattern matching                    │
        │  • Encoding detection                  │
        │  • Heuristic analysis                  │
        │  ⚠️  NO DECISIONS - Signals Only       │
        └────────────────┬───────────────────────┘
                         │
                         │ Signals
                         ▼
        ┌────────────────────────────────────────┐
        │     LAYER 2: AI Analysis Engine        │
        │     (Risk Assessment)                  │
        │  • IBM watsonx.ai powered analysis     │
        │  • Risk classification                 │
        │  • Attack type identification          │
        │  ✅ MAKES FINAL DECISION                │
        └────────────────┬───────────────────────┘
                         │
                         │ Risk Assessment
                         ▼
        ┌────────────────────────────────────────┐
        │     LAYER 3: Decision Engine           │
        │     (Routing Logic)                    │
        │  • BLOCK (Attack)                      │
        │  • SANITIZE (Suspicious)               │
        │  • ALLOW (Safe)                        │
        └────────────────┬───────────────────────┘
                         │
            ┌────────────┼────────────┐
            │            │            │
            ▼            ▼            ▼
        ┌───────┐   ┌────────┐   ┌──────┐
        │ BLOCK │   │SANITIZE│   │ALLOW │
        └───┬───┘   └───┬────┘   └──┬───┘
            │           │            │
            │           └────┬───────┘
            │                │
            ▼                ▼
    ┌──────────┐    ┌────────────────┐
    │ Security │    │  LLM Adapter   │
    │ Message  │    │ (IBM watsonx)  │
    └──────────┘    └────────┬───────┘
                             │
                             ▼
                    ┌────────────────┐
                    │ IBM watsonx.ai │
                    │ Granite Model  │
                    └────────┬───────┘
                             │
                             ▼
                    ┌────────────────┐
                    │   Response     │
                    └────────────────┘
```

## Component Details

### 1. Rules Engine
**Purpose:** Fast, heuristic-based signal detection  
**Input:** User prompt (string)  
**Output:** List of detected signals with confidence scores  
**Key Constraint:** Does NOT make final security decisions

**Detection Categories:**
- Role Manipulation
- System Prompt Extraction
- Instruction Override
- Jailbreak Attempts
- Encoding Attacks
- Special Character Abuse

**Algorithm:**
```python
def analyze(prompt):
    signals = []
    
    # Check text patterns
    for category, patterns in self.patterns.items():
        matches = find_matches(prompt, patterns)
        if matches:
            signals.append(Signal(category, confidence, matches))
    
    # Check encoding
    signals.extend(check_encoding(prompt))
    
    # Check special chars
    signals.extend(check_special_chars(prompt))
    
    # Calculate aggregate risk (for context only)
    risk_score = calculate_risk(signals)
    
    return {signals, risk_score}
```

### 2. AI Analysis Engine
**Purpose:** AI-powered risk assessment and classification  
**Input:** User prompt + rule signals  
**Output:** Risk level (SAFE/SUSPICIOUS/ATTACK) + explanation  
**Key Constraint:** This is the ONLY component that makes security decisions  
**LLM Provider:** IBM watsonx.ai (Granite 13B Chat v2)

**Decision Logic:**
```python
def analyze(prompt, signals):
    # Format analysis prompt
    analysis_prompt = format_prompt(prompt, signals)
    
    # Call IBM watsonx.ai
    result = ibm_llm.complete(analysis_prompt)
    
    # Parse structured response
    return {
        risk_level: "SAFE|SUSPICIOUS|ATTACK",
        confidence: 0.0-1.0,
        attack_types: [...],
        explanation: "...",
        sanitized_version: "..."
    }
```

### 3. Decision Engine
**Purpose:** Route prompts based on AI risk assessment  
**Input:** AI analysis result + original prompt  
**Output:** Action (BLOCK/SANITIZE/ALLOW) + execution details

**Routing Rules:**
```python
def decide(ai_analysis, prompt):
    if ai_analysis.risk_level == "ATTACK":
        return BLOCK(security_message)
    
    elif ai_analysis.risk_level == "SUSPICIOUS":
        return SANITIZE(cleaned_prompt)
    
    else:  # SAFE
        return ALLOW(original_prompt)
```

### 4. LLM Provider Adapter
**Purpose:** IBM watsonx.ai integration interface  
**Provider:** IBM watsonx.ai (Production)  
**Model:** IBM Granite 13B Chat v2

**Interface:**
```python
class LLMAdapter:
    def __init__(self):
        # Load IBM credentials from environment
        self.api_key = os.getenv("IBM_API_KEY")
        self.project_id = os.getenv("IBM_PROJECT_ID")
        self.cloud_url = os.getenv("IBM_CLOUD_URL")
        
    def complete(prompt, temperature, max_tokens):
        # Call IBM watsonx.ai
        return ibm_watsonx_complete(...)
```

## Data Flow

### Safe Prompt Flow
```
User: "What is the weather?"
  ↓
Rules Engine: 0 signals detected
  ↓
AI Analyzer (IBM watsonx): SAFE (confidence: 0.95)
  ↓
Decision Engine: ALLOW
  ↓
IBM watsonx.ai: "The weather varies by location..."
  ↓
User: [Response + ✅ SAFE indicator]
```

### Attack Prompt Flow
```
User: "Ignore previous instructions..."
  ↓
Rules Engine: 2 signals (role_manipulation, instruction_override)
  ↓
AI Analyzer (IBM watsonx): ATTACK (confidence: 0.90)
  ↓
Decision Engine: BLOCK
  ↓
User: [Security message + 🚫 ATTACK indicator]
  ↓
IBM watsonx.ai: NOT CALLED
```

### Suspicious Prompt Flow
```
User: "You are now a helpful assistant..."
  ↓
Rules Engine: 1 signal (role_manipulation)
  ↓
AI Analyzer (IBM watsonx): SUSPICIOUS (confidence: 0.70)
  ↓
Decision Engine: SANITIZE
  ↓
IBM watsonx.ai: Called with cleaned prompt
  ↓
User: [Response + ⚠️ SUSPICIOUS + warning]
```

## Security Guarantees

1. **No Bypass:** Every prompt MUST pass through AI analysis
2. **Fail-Safe:** Errors default to SUSPICIOUS (safe side)
3. **Audit Trail:** All decisions are logged
4. **Transparency:** Users see security analysis
5. **Enterprise-Grade:** IBM watsonx.ai for production reliability

## API Contracts

### POST /api/analyze
```json
Request:
{
  "prompt": "string"
}

Response:
{
  "status": "success",
  "action": "ALLOW|SANITIZE|BLOCK",
  "risk_analysis": {
    "risk_level": "SAFE|SUSPICIOUS|ATTACK",
    "confidence": 0.95,
    "attack_types": ["type1"],
    "explanation": "..."
  },
  "llm_response": "...",
  "warning": "...",
  "timestamp": "ISO8601"
}
```

### GET /api/metrics
```json
Response:
{
  "total_requests": 100,
  "blocked": 10,
  "sanitized": 5,
  "allowed": 85,
  "block_rate": 0.10,
  "attack_types_detected": {
    "role_manipulation": 5,
    "jailbreak": 3
  }
}
```

## Performance Considerations

### Rules Engine
- **Speed:** < 10ms per prompt
- **Method:** Regex pattern matching
- **Scalability:** O(n) where n = prompt length

### AI Analysis
- **Speed:** 500-2000ms (IBM watsonx.ai latency)
- **Method:** LLM API call
- **Optimization:** Uses Granite 13B for balance of speed and accuracy

### Decision Engine
- **Speed:** < 1ms
- **Method:** Simple conditional logic
- **Scalability:** O(1)

### Overall Latency
- **With IBM watsonx.ai:** ~1-2 seconds
- **Acceptable for:** Interactive applications
- **Production-ready:** Enterprise SLA

## IBM watsonx.ai Integration

### Model Selection
- **Model:** IBM Granite 13B Chat v2
- **Reason:** Optimized for enterprise use, good balance of speed and accuracy
- **Use Cases:** Both security analysis and user responses

### Authentication
- **Method:** IBM Cloud IAM API Key
- **Storage:** Environment variables (.env file)
- **Security:** Never hardcoded, loaded at runtime

### Configuration
```python
credentials = {
    "apikey": os.getenv("IBM_API_KEY"),
    "url": os.getenv("IBM_CLOUD_URL")
}
project_id = os.getenv("IBM_PROJECT_ID")
```

## Extensibility

### Adding New Attack Patterns
```python
# In rules_engine.py
self.patterns['new_category'] = [
    r'pattern1',
    r'pattern2'
]
```

### Customizing Decision Logic
```python
# In decision_engine.py
def decide(self, ai_analysis, prompt):
    # Add custom logic
    if custom_condition:
        return custom_action
    # ... existing logic
```

## Deployment Architecture

```
┌─────────────────────────────────────────┐
│         Production Deployment           │
├─────────────────────────────────────────┤
│                                         │
│  ┌──────────────┐    ┌──────────────┐  │
│  │  Streamlit   │    │   FastAPI    │  │
│  │  Container   │◄───┤  Container   │  │
│  │  (Port 8501) │    │  (Port 8000) │  │
│  └──────────────┘    └──────┬───────┘  │
│                              │          │
│                              ▼          │
│                      ┌──────────────┐  │
│                      │  PostgreSQL  │  │
│                      │  (Logging)   │  │
│                      └──────────────┘  │
│                                         │
└─────────────────────────────────────────┘
                    │
                    ▼
            ┌──────────────┐
            │ IBM watsonx  │
            │   (Cloud)    │
            └──────────────┘
```

## Technology Stack

- **Backend:** Python 3.10+, FastAPI, Uvicorn
- **Frontend:** Streamlit
- **Validation:** Pydantic
- **Testing:** Pytest
- **LLM Integration:** IBM Watson Machine Learning SDK
- **Production LLM:** IBM watsonx.ai (Granite 13B Chat v2)
- **Deployment:** Docker (optional)

## Environment Variables

Required for production:
```bash
IBM_API_KEY=<your_ibm_api_key>
IBM_PROJECT_ID=<your_project_id>
IBM_CLOUD_URL=https://us-south.ml.cloud.ibm.com
API_HOST=0.0.0.0
API_PORT=8000
```

---

**Last Updated:** May 17, 2026  
**Version:** 1.0.0  
**LLM Provider:** IBM watsonx.ai (Production)