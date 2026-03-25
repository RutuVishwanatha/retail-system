import os
import requests
from flask import Blueprint, request, jsonify, g
from services.supabase_client import supabase
from utils.decorators import login_required

chatbot_bp = Blueprint('chatbot', __name__, url_prefix='/api/chat')

ai_api_key = os.environ.get('AI_API_KEY')

@chatbot_bp.route('/', methods=['POST'])
@login_required
def chat():
    user_message = request.json.get('message', '').strip()
    
    if not ai_api_key:
        return jsonify({
            'reply': 'AI assistant is currently disabled (No API Key provided in .env). Please set AI_API_KEY.'
        })

    # Optional: fetch a quick snapshot for context
    try:
        inv_data = supabase.table('inventory').select('quantity, products(name)').limit(5).execute()
        snapshot = "\n".join([f"{item['products']['name']}: {item['quantity']} in stock" for item in inv_data.data]) if inv_data.data else "No inventory data."
    except Exception:
        snapshot = "Unable to retrieve real-time inventory."

    system_prompt = f"""
    You are an intelligent AI assistant for a Retail Store Management System. 
    You help staff and administrators navigate the system and understand data.
    Be concise, helpful, and professional.
    
    Here is a quick snapshot of some current inventory details (for context if asked):
    {snapshot}
    """

    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={ai_api_key}"
        
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": system_prompt + "\n\nUser query: " + user_message}
                    ]
                }
            ]
        }
        
        headers = {'Content-Type': 'application/json'}
        response = requests.post(url, json=payload, headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            try:
                reply_text = data['candidates'][0]['content']['parts'][0]['text']
            except (KeyError, IndexError):
                reply_text = "Sorry, I received an invalid response format from the AI."
            return jsonify({'reply': reply_text})
        else:
            return jsonify({'reply': f"API Error: {response.text}"})
            
    except Exception as e:
        return jsonify({'reply': f'Error generating AI response: {str(e)}'}), 500
