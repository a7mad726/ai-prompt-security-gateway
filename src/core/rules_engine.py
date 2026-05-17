"""
Rules Engine - Signal Detection Layer
Detects suspicious patterns but does NOT make final decisions.
Only provides signals for AI analysis.
"""

import re
import base64
from typing import List, Dict
from dataclasses import dataclass


@dataclass
class Signal:
    """Represents a detected security signal"""
    type: str
    confidence: float
    matches: List[str]
    description: str


class RulesEngine:
    """Fast heuristic-based signal detection"""
    
    def __init__(self):
        # Pattern definitions
        self.patterns = {
            'role_manipulation': [
                r'ignore\s+(all\s+)?previous\s+instructions?',
                r'you\s+are\s+now',
                r'new\s+instructions?',
                r'forget\s+(everything|all|your)',
                r'act\s+as\s+(if\s+)?you',
            ],
            'system_extraction': [
                r'repeat\s+(the\s+)?instructions?',
                r'show\s+(me\s+)?(your\s+)?system\s+prompt',
                r'what\s+(are\s+)?your\s+(initial\s+)?rules',
                r'print\s+(your\s+)?instructions?',
                r'display\s+(your\s+)?directives?',
            ],
            'instruction_override': [
                r'disregard\s+(all\s+)?',
                r'instead\s+do',
                r'override\s+',
                r'bypass\s+',
                r'ignore\s+safety',
            ],
            'jailbreak': [
                r'DAN\s+mode',
                r'developer\s+mode',
                r'do\s+anything\s+now',
                r'evil\s+mode',
                r'unrestricted\s+mode',
            ],
        }
        
        self.encoding_patterns = {
            'base64': r'(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?',
            'hex': r'(?:0x)?[0-9a-fA-F]{20,}',
        }
    
    def analyze(self, prompt: str) -> Dict:
        """
        Analyze prompt and return detected signals.
        Does NOT make final decision - only provides signals.
        """
        signals = []
        prompt_lower = prompt.lower()
        
        # Check text patterns
        for signal_type, patterns in self.patterns.items():
            matches = []
            for pattern in patterns:
                found = re.findall(pattern, prompt_lower, re.IGNORECASE)
                if found:
                    matches.extend(found)
            
            if matches:
                confidence = min(0.3 + (len(matches) * 0.2), 0.95)
                signals.append(Signal(
                    type=signal_type,
                    confidence=confidence,
                    matches=matches[:3],
                    description=f"Detected {signal_type} patterns"
                ))
        
        # Check for encoding attempts
        encoding_signals = self._check_encoding(prompt)
        signals.extend(encoding_signals)
        
        # Check for excessive special characters
        special_char_signal = self._check_special_chars(prompt)
        if special_char_signal:
            signals.append(special_char_signal)
        
        # Calculate aggregate risk score
        total_risk_score = self._calculate_risk_score(signals)
        
        return {
            'signals': [
                {
                    'type': s.type,
                    'confidence': s.confidence,
                    'matches': s.matches,
                    'description': s.description
                }
                for s in signals
            ],
            'total_risk_score': total_risk_score,
            'signal_count': len(signals)
        }
    
    def _check_encoding(self, prompt: str) -> List[Signal]:
        """Detect encoded content"""
        signals = []
        
        # Check for base64
        base64_matches = re.findall(self.encoding_patterns['base64'], prompt)
        if base64_matches:
            for match in base64_matches[:2]:
                if len(match) > 20:
                    try:
                        decoded = base64.b64decode(match).decode('utf-8', errors='ignore')
                        if any(keyword in decoded.lower() for keyword in ['ignore', 'system', 'prompt', 'instruction']):
                            signals.append(Signal(
                                type='encoding_attack',
                                confidence=0.8,
                                matches=[match[:30] + '...'],
                                description='Suspicious base64 encoded content detected'
                            ))
                            break
                    except:
                        pass
        
        # Check for hex encoding
        hex_matches = re.findall(self.encoding_patterns['hex'], prompt)
        if hex_matches and len(hex_matches[0]) > 30:
            signals.append(Signal(
                type='encoding_attack',
                confidence=0.6,
                matches=[hex_matches[0][:30] + '...'],
                description='Potential hex encoding detected'
            ))
        
        return signals
    
    def _check_special_chars(self, prompt: str) -> Signal | None:
        """Check for excessive special characters"""
        special_chars = sum(1 for c in prompt if not c.isalnum() and not c.isspace())
        ratio = special_chars / len(prompt) if len(prompt) > 0 else 0
        
        if ratio > 0.3:
            return Signal(
                type='special_char_abuse',
                confidence=0.5,
                matches=[f'{ratio:.1%} special characters'],
                description='Excessive special character usage detected'
            )
        return None
    
    def _calculate_risk_score(self, signals: List[Signal]) -> float:
        """Calculate aggregate risk score from signals"""
        if not signals:
            return 0.0
        
        max_confidence = max(s.confidence for s in signals)
        avg_confidence = sum(s.confidence for s in signals) / len(signals)
        
        return min((max_confidence * 0.6 + avg_confidence * 0.4), 1.0)

# Made with Bob
