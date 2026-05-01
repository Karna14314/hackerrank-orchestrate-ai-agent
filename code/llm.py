import json
import os
from openai import OpenAI
from config import NVIDIA_API_KEY, NVIDIA_BASE_URL, MODEL_NAME, MAX_TOKENS, TEMPERATURE

client = OpenAI(
    base_url=NVIDIA_BASE_URL,
    api_key=NVIDIA_API_KEY
)

def triage(ticket: dict, context_chunks: list[dict]) -> dict:
    """
    Returns dict with keys: status, product_area, response, justification, request_type
    """
    context_text = "\n\n".join([c["text"] for c in context_chunks])
    
    from prompts import SYSTEM_PROMPT, TRIAGE_PROMPT_TEMPLATE
    
    prompt = TRIAGE_PROMPT_TEMPLATE.format(
        company=ticket.get("Company", "Unknown"),
        subject=ticket.get("Subject", "No Subject"),
        message=ticket.get("Issue", ""),
        context=context_text
    )
    
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            max_tokens=MAX_TOKENS,
            temperature=TEMPERATURE,
            # Some older OpenAI SDK versions might not support response_format in this way
            # but usually NVIDIA Build API handles it or we parse the string.
        )
        
        content = response.choices[0].message.content
        # Ensure it's clean JSON (strip markdown if present)
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
            
        return json.loads(content)
    except Exception as e:
        print(f"LLM Error: {e}")
        return {
            "status": "escalated",
            "product_area": "unknown",
            "response": "I apologize, but I am having trouble processing your request right now. I am escalating this to a human agent.",
            "justification": f"LLM or API error: {str(e)}",
            "request_type": "invalid"
        }
