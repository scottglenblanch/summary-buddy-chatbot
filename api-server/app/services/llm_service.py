"""
LLM service - generate answers with the configured chat model
"""

from typing import List, Dict, Optional
import logging

from ai_models import create_chat_model
from langchain_core.messages import HumanMessage, SystemMessage

logger = logging.getLogger(__name__)


class LLMService:
    """Generate answers with the chat model chosen by LLM_PROVIDER / LLM_MODEL (see ai-models)"""
    
    def __init__(self):
        """Initialize LLM service"""
        self.chat_model = create_chat_model()
    
    def generate_answer(
        self,
        question: str,
        context: str,
        system_prompt: Optional[str] = None
    ) -> str:
        """
        Generate an answer to the question from the retrieved context
        
        Args:
            question: User's question
            context: Retrieved context from vector database
            system_prompt: Custom system prompt (optional)
        
        Returns:
            Generated answer
        """
        try:
            if system_prompt is None:
                system_prompt = (
                    "You are a helpful Game Master for a role-playing game. "
                    "Answer questions based on the provided context from the knowledge base. "
                    "If the context doesn't contain the answer, say so. "
                    "Be concise and maintain the tone of a fantasy game master."
                )
            
            # Build the user message with context
            user_message = f"""Context from the knowledge base:
{context}

Question: {question}

Please provide a helpful answer based on the context above."""
            
            logger.debug(f"Generating answer for question: {question[:50]}...")
            
            response = self.chat_model.invoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_message),
            ])
            
            # .text joins the text blocks (some providers also return thinking blocks)
            answer = response.text
            usage = response.usage_metadata or {}
            logger.debug(f"Generated answer (tokens: {usage.get('total_tokens', 'unknown')})")
            
            return answer
        
        except Exception as e:
            logger.error(f"Failed to generate answer: {e}")
            raise
    
    def extract_sources(self, documents: List[Dict[str, str]]) -> List[str]:
        """
        Extract source references from documents
        
        Args:
            documents: List of documents with metadata
        
        Returns:
            List of source references
        """
        sources = []
        for doc in documents:
            metadata = doc.get("metadata", {})
            
            # Extract relevant metadata for source
            source_ref = metadata.get("title", "Unknown")
            if "page_number" in metadata:
                source_ref += f" (page {metadata['page_number']})"
            
            sources.append(source_ref)
        
        return sources
