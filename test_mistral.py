"""
Test Mistral API connectivity
"""
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

async def test_mistral():
    from langchain_mistralai import ChatMistralAI
    from langchain_core.messages import HumanMessage, SystemMessage
    
    api_key = os.getenv("MISTRAL_API_KEY")
    
    if not api_key:
        print("❌ MISTRAL_API_KEY not found in .env")
        print("Add: MISTRAL_API_KEY=your-key-here")
        return
    
    print(f"✓ API key found: {api_key[:10]}...")
    
    try:
        llm = ChatMistralAI(
            model="mistral-large-latest",
            mistral_api_key=api_key,
            temperature=0.7
        )
        
        messages = [
            SystemMessage(content="You are a helpful assistant."),
            HumanMessage(content="Say 'hello' in one word")
        ]
        
        print("Testing Mistral API...")
        response = await llm.ainvoke(messages)
        print(f"✓ Mistral works! Response: {response.content}")
        
    except Exception as e:
        print(f"❌ Mistral API error: {e}")
        print("Check your API key at: https://console.mistral.ai/")

if __name__ == "__main__":
    asyncio.run(test_mistral())
