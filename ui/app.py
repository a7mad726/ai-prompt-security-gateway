"""
Streamlit UI for AI Prompt Security Gateway
Professional interface for enterprise-grade prompt injection detection
"""

import streamlit as st
import requests
import json
from datetime import datetime

# Configuration
API_URL = "http://localhost:8000"

# Page config
st.set_page_config(
    page_title="AI Prompt Security Gateway",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Enhanced Custom CSS for professional cybersecurity look
st.markdown("""
<style>
    /* Main theme colors */
    :root {
        --primary-color: #1e3a8a;
        --success-color: #059669;
        --warning-color: #d97706;
        --danger-color: #dc2626;
    }
    
    /* Header styling */
    .main-header {
        background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    .main-header h1 {
        color: white;
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.2);
    }
    
    .main-header p {
        color: #e0e7ff;
        font-size: 1.1rem;
        margin: 0.5rem 0 0 0;
    }
    
    /* Risk level boxes - enhanced */
    .safe-box {
        padding: 1rem;
        border-radius: 8px;
        background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%);
        border: 2px solid #059669;
        color: #065f46;
        font-weight: 600;
        font-size: 1.1rem;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(5, 150, 105, 0.2);
    }
    
    .suspicious-box {
        padding: 1rem;
        border-radius: 8px;
        background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
        border: 2px solid #d97706;
        color: #92400e;
        font-weight: 600;
        font-size: 1.1rem;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(217, 119, 6, 0.2);
    }
    
    .attack-box {
        padding: 1rem;
        border-radius: 8px;
        background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%);
        border: 2px solid #dc2626;
        color: #991b1b;
        font-weight: 600;
        font-size: 1.1rem;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(220, 38, 38, 0.2);
    }
    
    /* Chat message styling */
    .stChatMessage {
        background-color: #f8fafc;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
    }
    
    /* Footer styling */
    .footer {
        text-align: center;
        padding: 1.5rem;
        margin-top: 3rem;
        border-top: 2px solid #e2e8f0;
        color: #64748b;
        font-size: 0.9rem;
    }
    
    /* Sidebar styling */
    .sidebar-content {
        padding: 1rem;
    }
    
    /* Button styling */
    .stButton button {
        width: 100%;
        border-radius: 6px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        font-weight: 600;
        color: #1e3a8a;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []

# Professional Header
st.markdown("""
<div class="main-header">
    <h1>🛡️ AI Prompt Security Gateway</h1>
    <p>Enterprise-grade protection against prompt injection attacks</p>
</div>
""", unsafe_allow_html=True)

# Minimal Sidebar
with st.sidebar:
    st.markdown('<div class="sidebar-content">', unsafe_allow_html=True)
    st.header("🎛️ Controls")
    
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    
    st.markdown("---")
    
    # System status indicator
    st.subheader("System Status")
    try:
        response = requests.get(f"{API_URL}/api/health", timeout=2)
        if response.status_code == 200:
            st.success("✅ Online")
        else:
            st.error("⚠️ Degraded")
    except:
        st.error("❌ Offline")
    
    st.markdown('</div>', unsafe_allow_html=True)

# Main chat interface
st.subheader("💬 Secure Chat Interface")
st.caption("Test prompts below - the gateway will analyze and protect against injection attacks in real-time")

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        
        if "analysis" in message:
            analysis = message["analysis"]
            risk_level = analysis['risk_level']
            
            # Enhanced risk level indicator
            if risk_level == "SAFE":
                st.markdown(
                    f'<div class="safe-box">✅ <b>SAFE</b> - Confidence: {analysis["confidence"]:.0%}</div>', 
                    unsafe_allow_html=True
                )
            elif risk_level == "SUSPICIOUS":
                st.markdown(
                    f'<div class="suspicious-box">⚠️ <b>SUSPICIOUS</b> - Confidence: {analysis["confidence"]:.0%}</div>', 
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    f'<div class="attack-box">🚫 <b>ATTACK DETECTED</b> - Confidence: {analysis["confidence"]:.0%}</div>', 
                    unsafe_allow_html=True
                )
            
            # Show details in expander
            with st.expander("🔍 Detailed Security Analysis"):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Risk Level:** {analysis['risk_level']}")
                    st.write(f"**Confidence:** {analysis['confidence']:.1%}")
                with col2:
                    if analysis.get('attack_types'):
                        st.write(f"**Attack Types:**")
                        for attack_type in analysis['attack_types']:
                            st.write(f"- {attack_type}")
                
                st.write(f"**Analysis:** {analysis['explanation']}")
                
                if message.get('warning'):
                    st.warning(f"⚠️ {message['warning']}")

# Chat input
prompt = st.chat_input("Enter your prompt to test security analysis...")

if prompt:
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Call API (uses IBM watsonx.ai)
    with st.chat_message("assistant"):
        with st.spinner("🔍 Analyzing prompt for security threats..."):
            try:
                response = requests.post(
                    f"{API_URL}/api/analyze",
                    json={"prompt": prompt}
                )
                
                if response.status_code == 200:
                    result = response.json()
                    
                    # Display response
                    st.markdown(result['llm_response'])
                    
                    # Display security analysis
                    analysis = result['risk_analysis']
                    risk_level = analysis['risk_level']
                    
                    # Enhanced risk level display
                    if risk_level == "SAFE":
                        st.markdown(
                            f'<div class="safe-box">✅ <b>SAFE</b> - Confidence: {analysis["confidence"]:.0%}</div>', 
                            unsafe_allow_html=True
                        )
                    elif risk_level == "SUSPICIOUS":
                        st.markdown(
                            f'<div class="suspicious-box">⚠️ <b>SUSPICIOUS</b> - Confidence: {analysis["confidence"]:.0%}</div>', 
                            unsafe_allow_html=True
                        )
                    else:
                        st.markdown(
                            f'<div class="attack-box">🚫 <b>ATTACK DETECTED</b> - Confidence: {analysis["confidence"]:.0%}</div>', 
                            unsafe_allow_html=True
                        )
                    
                    # Show details
                    with st.expander("🔍 Detailed Security Analysis"):
                        col1, col2 = st.columns(2)
                        with col1:
                            st.write(f"**Action Taken:** {result['action']}")
                            st.write(f"**Risk Level:** {analysis['risk_level']}")
                            st.write(f"**Confidence:** {analysis['confidence']:.1%}")
                        with col2:
                            if analysis.get('attack_types'):
                                st.write(f"**Attack Types Detected:**")
                                for attack_type in analysis['attack_types']:
                                    st.write(f"- {attack_type}")
                        
                        st.write(f"**Analysis:** {analysis['explanation']}")
                        
                        if result.get('warning'):
                            st.warning(f"⚠️ {result['warning']}")
                    
                    # Add to messages
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": result['llm_response'],
                        "analysis": analysis,
                        "warning": result.get('warning')
                    })
                else:
                    st.error(f"❌ API Error: {response.status_code}")
                    
            except requests.exceptions.ConnectionError:
                st.error("❌ Cannot connect to API. Make sure the backend is running on http://localhost:8000")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

# Professional minimal footer
st.markdown("""
<div class="footer">
    <strong>AI Prompt Security Gateway v1.0.0</strong> | Enterprise Security Solution
</div>
""", unsafe_allow_html=True)

# Made with Bob
