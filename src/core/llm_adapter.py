"""
LLM Provider Adapter
Production interface for IBM watsonx.ai integration.
"""

import os
from typing import Dict, Optional


class LLMAdapter:
    """IBM watsonx.ai LLM interface"""
    
    def __init__(self):
        """
        Initialize IBM watsonx.ai adapter.
        Loads credentials from environment variables.
        """
        self.provider = "ibm_watsonx"
        self.api_key = os.getenv("IBM_API_KEY")
        self.project_id = os.getenv("IBM_PROJECT_ID")
        self.cloud_url = os.getenv("IBM_CLOUD_URL", "https://us-south.ml.cloud.ibm.com")
        
        if not self.api_key or not self.project_id:
            raise ValueError(
                "IBM watsonx.ai credentials not configured. "
                "Please set IBM_API_KEY and IBM_PROJECT_ID environment variables."
            )
        
        self._init_watsonx()
    
    def _init_watsonx(self):
        """Initialize IBM watsonx.ai client"""
        try:
            from ibm_watson_machine_learning.foundation_models import Model
            from ibm_watson_machine_learning.metanames import GenTextParamsMetaNames as GenParams
            
            self.model_id = "ibm/granite-3-8b-instruct"
            self.Model = Model
            self.GenParams = GenParams
            
        except ImportError:
            raise ImportError(
                "IBM watsonx.ai SDK not installed. "
                "Install with: pip install ibm-watson-machine-learning"
            )
    
    def complete(self, prompt: str, system_prompt: Optional[str] = None, 
                 temperature: float = 0.7, max_tokens: int = 500) -> str:
        """
        Get completion from IBM watsonx.ai.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            
        Returns:
            LLM response text
        """
        # Prepare parameters
        parameters = {
            self.GenParams.DECODING_METHOD: "greedy" if temperature < 0.1 else "sample",
            self.GenParams.MAX_NEW_TOKENS: max_tokens,
            self.GenParams.MIN_NEW_TOKENS: 1,
            self.GenParams.TEMPERATURE: temperature,
            self.GenParams.TOP_K: 50,
            self.GenParams.TOP_P: 1
        }
        
        # Format prompt with system context if provided
        if system_prompt:
            formatted_prompt = f"{system_prompt}\n\nUser: {prompt}\n\nAssistant:"
        else:
            formatted_prompt = prompt
        
        # Initialize model
        model = self.Model(
            model_id=self.model_id,
            params=parameters,
            credentials={
                "apikey": self.api_key,
                "url": self.cloud_url
            },
            project_id=self.project_id
        )
        
        # Generate response
        response = model.generate_text(prompt=formatted_prompt)
        
        return response
    
    def get_provider_info(self) -> Dict:
        """Get information about current provider"""
        return {
            'provider': self.provider,
            'model': self.model_id,
            'api_key_configured': bool(self.api_key),
            'project_id_configured': bool(self.project_id)
        }


class SecurityAnalysisLLM:
    """
    Specialized LLM client for security analysis.
    Uses IBM watsonx.ai optimized for classification.
    """
    
    def __init__(self):
        self.adapter = LLMAdapter()
    
    def complete(self, prompt: str, temperature: float = 0.1, max_tokens: int = 500) -> str:
        """
        Complete with settings optimized for security analysis.
        Low temperature for consistent, deterministic responses.
        """
        return self.adapter.complete(
            prompt=prompt,
            temperature=temperature,
            max_tokens=max_tokens
        )

# Made with Bob
