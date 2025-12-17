from typing import Optional
from langchain_mistralai import ChatMistralAI
from langchain_community.llms import Ollama
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from ..config import settings


class LLMProvider:
    """Wrapper for LLM providers (Mistral AI or Ollama)"""

    def __init__(self):
        self.provider = settings.LLM_PROVIDER
        self.llm = self._initialize_llm()

    def _initialize_llm(self):
        """Initialize the LLM based on provider setting"""
        if self.provider == "mistral":
            if not settings.MISTRAL_API_KEY:
                raise ValueError("MISTRAL_API_KEY not set in environment")
            return ChatMistralAI(
                model=settings.MISTRAL_MODEL,
                mistral_api_key=settings.MISTRAL_API_KEY,
                temperature=0.7
            )
        elif self.provider == "ollama":
            return Ollama(
                base_url=settings.OLLAMA_BASE_URL,
                model=settings.OLLAMA_MODEL,
                temperature=0.7
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")

    async def generate_response(
        self,
        system_prompt: str,
        user_message: str,
        conversation_history: Optional[list] = None
    ) -> str:
        """
        Generate a response from the LLM

        Args:
            system_prompt: System instructions for the LLM
            user_message: User's current message
            conversation_history: Previous conversation (list of dicts with 'role' and 'content')

        Returns:
            LLM's response as string
        """
        messages = [SystemMessage(content=system_prompt)]

        # Add conversation history
        if conversation_history:
            for msg in conversation_history[-10:]:  # Keep last 10 messages for context
                if msg["role"] == "user":
                    messages.append(HumanMessage(content=msg["content"]))
                elif msg["role"] == "assistant":
                    messages.append(AIMessage(content=msg["content"]))

        # Add current user message
        messages.append(HumanMessage(content=user_message))

        # Generate response
        if self.provider == "mistral":
            response = await self.llm.ainvoke(messages)
            return response.content
        else:  # ollama
            # Ollama doesn't support async in langchain-community yet
            response = self.llm.invoke(self._format_messages_for_ollama(messages))
            return response

    def _format_messages_for_ollama(self, messages: list) -> str:
        """Format messages as a single prompt for Ollama"""
        formatted = ""
        for msg in messages:
            if isinstance(msg, SystemMessage):
                formatted += f"System: {msg.content}\n\n"
            elif isinstance(msg, HumanMessage):
                formatted += f"User: {msg.content}\n\n"
            elif isinstance(msg, AIMessage):
                formatted += f"Assistant: {msg.content}\n\n"
        formatted += "Assistant: "
        return formatted

    async def classify_intent(self, user_message: str) -> str:
        """
        Classify user's intent from their message
        Returns: "discovery", "tracking", "return", "support", "greeting"
        """
        system_prompt = """You are an intent classifier for an e-commerce chatbot.
Classify the user's message into ONE of these categories:
- discovery: User wants to find/buy products
- tracking: User wants to track their order
- return: User wants to return/exchange products
- support: User needs help or has questions
- greeting: User is greeting or making small talk

Respond with ONLY the category name, nothing else."""

        response = await self.generate_response(system_prompt, user_message)
        intent = response.strip().lower()

        # Validate intent
        valid_intents = ["discovery", "tracking", "return", "support", "greeting"]
        if intent in valid_intents:
            return intent
        return "support"  # Default fallback


# Global LLM provider instance
llm_provider = LLMProvider()
