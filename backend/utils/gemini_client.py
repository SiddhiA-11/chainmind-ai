import os
import logging
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

def get_gemini_enhancements(query: str, shipment_data: dict = None, weather_data: dict = None) -> dict:
    """Fallback-safe wrapper around Gemini API"""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return {}
    
    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        prompt = f"""
You are an AI logistics assistant analyzing a shipment risk.
User Query: {query}
Shipment Data: {shipment_data or 'None'}
Weather Data: {weather_data or 'None'}

Return ONLY valid JSON with exactly these 4 keys (no markdown blocks, just raw JSON):
{{
  "ai_refined_query": "Analyze shipment for weather, congestion, ETA risk...",
  "ai_explanation": "Shipment risk is elevated due to...",
  "ai_recommendation": "- reroute suggested\\n- monitor shipment",
  "ai_summary": "AI predicts moderate disruption risk..."
}}
"""
        response = model.generate_content(prompt)
        text = response.text.strip()
        
        if text.startswith("```json"):
            text = text[7:-3].strip()
        elif text.startswith("```"):
            text = text[3:-3].strip()
            
        import json
        result = json.loads(text)
        
        return {
            "ai_refined_query": result.get("ai_refined_query", ""),
            "ai_explanation": result.get("ai_explanation", ""),
            "ai_recommendation": result.get("ai_recommendation", ""),
            "ai_summary": result.get("ai_summary", "")
        }
    except Exception as e:
        logger.error(f"Gemini API error: {e}")
        return {}
