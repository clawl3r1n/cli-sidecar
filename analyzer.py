import asyncio
import os
import openai

# Mock analysis function (replace with real LLM call)
async def analyze_chunk(text_chunk):
    """
    Simulates AI analysis of the output.
    If an OpenAI key is set, it will actually call GPT-3.5-turbo.
    Otherwise, it returns mock insights.
    """
    
    # Simple regex-based triggers for demo
    if "error" in text_chunk.lower():
        return "⚠️ **Error Detected!**\nDebugging Tip: Check syntax or missing dependencies. Use `pip install` if needed."
    
    if "http" in text_chunk.lower():
        return "🔗 **Network Request**\nDid you know? You can use `curl -I` to check headers without downloading the body."

    if "python" in text_chunk.lower():
        return "🐍 **Python Tip**\nConsider using `virtualenv` to isolate dependencies for this project."

    # If key exists, try real LLM (slow, but smart)
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key and len(text_chunk) > 50:
        try:
            client = openai.AsyncOpenAI(api_key=api_key)
            response = await client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful coding tutor. Analyze the CLI output provided and give 1 short, insightful tip or explanation (max 2 sentences)."},
                    {"role": "user", "content": f"Output:\n{text_chunk[:500]}"}
                ],
                max_tokens=60
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"❌ AI Error: {str(e)}"
            
    return None
