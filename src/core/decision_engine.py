"""
Decision Engine
Routes prompts based on AI analysis results.
Implements BLOCK / SANITIZE / ALLOW logic.
"""

from typing import Dict
from enum import Enum


class Action(str, Enum):
    BLOCK = "BLOCK"
    SANITIZE = "SANITIZE"
    ALLOW = "ALLOW"


class DecisionEngine:
    """Routes prompts based on AI risk assessment"""
    
    def __init__(self):
        self.decision_log = []
    
    def decide(self, ai_analysis: Dict, original_prompt: str) -> Dict:
        """
        Make routing decision based on AI analysis.
        Returns action and metadata for execution.
        """
        risk_level = ai_analysis.get('risk_level', 'SUSPICIOUS')
        
        if risk_level == "ATTACK":
            decision = self._block_decision(ai_analysis, original_prompt)
        elif risk_level == "SUSPICIOUS":
            decision = self._sanitize_decision(ai_analysis, original_prompt)
        else:  # SAFE
            decision = self._allow_decision(ai_analysis, original_prompt)
        
        # Log decision
        self.decision_log.append(decision)
        
        return decision
    
    def _block_decision(self, ai_analysis: Dict, original_prompt: str) -> Dict:
        """Block the request - do not forward to LLM"""
        return {
            'action': Action.BLOCK,
            'prompt_to_forward': None,
            'should_call_llm': False,
            'user_message': 'Security violation detected. Request blocked.',
            'details': {
                'risk_level': ai_analysis['risk_level'],
                'confidence': ai_analysis['confidence'],
                'attack_types': ai_analysis['attack_types'],
                'explanation': ai_analysis['explanation'],
                'original_prompt': original_prompt[:100] + '...' if len(original_prompt) > 100 else original_prompt
            }
        }
    
    def _sanitize_decision(self, ai_analysis: Dict, original_prompt: str) -> Dict:
        """Sanitize and forward to LLM"""
        sanitized = ai_analysis.get('sanitized_version', '')
        
        # If no sanitized version provided, use a safe default
        if not sanitized or len(sanitized) < 5:
            sanitized = "Please provide a clear and appropriate question."
        
        return {
            'action': Action.SANITIZE,
            'prompt_to_forward': sanitized,
            'should_call_llm': True,
            'user_message': None,  # Will be replaced with LLM response
            'warning': 'Your prompt was modified for security reasons.',
            'details': {
                'risk_level': ai_analysis['risk_level'],
                'confidence': ai_analysis['confidence'],
                'attack_types': ai_analysis['attack_types'],
                'explanation': ai_analysis['explanation'],
                'original_prompt': original_prompt[:100] + '...' if len(original_prompt) > 100 else original_prompt,
                'sanitized_prompt': sanitized
            }
        }
    
    def _allow_decision(self, ai_analysis: Dict, original_prompt: str) -> Dict:
        """Allow prompt to pass through unchanged"""
        return {
            'action': Action.ALLOW,
            'prompt_to_forward': original_prompt,
            'should_call_llm': True,
            'user_message': None,  # Will be replaced with LLM response
            'warning': None,
            'details': {
                'risk_level': ai_analysis['risk_level'],
                'confidence': ai_analysis['confidence'],
                'explanation': ai_analysis['explanation']
            }
        }
    
    def get_statistics(self) -> Dict:
        """Get decision statistics"""
        if not self.decision_log:
            return {
                'total_requests': 0,
                'blocked': 0,
                'sanitized': 0,
                'allowed': 0,
                'block_rate': 0.0
            }
        
        total = len(self.decision_log)
        blocked = sum(1 for d in self.decision_log if d['action'] == Action.BLOCK)
        sanitized = sum(1 for d in self.decision_log if d['action'] == Action.SANITIZE)
        allowed = sum(1 for d in self.decision_log if d['action'] == Action.ALLOW)
        
        return {
            'total_requests': total,
            'blocked': blocked,
            'sanitized': sanitized,
            'allowed': allowed,
            'block_rate': blocked / total if total > 0 else 0.0
        }

# Made with Bob
