from django.shortcuts import render
import os 
import requests
from requests.exceptions import HTTPError
from dotenv import load_dotenv
from rest_framework.decorators import api_view
from rest_framework.response import Response

load_dotenv()
# ✅ 1. Read the correct environment variable for your OpenRouter key
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

@api_view(["POST"])
def generate_blog(request):
    keyword = request.data.get("keyword", "")
    if not keyword:
        return Response({"error": "Keyword is required"}, status=400)
    
    prompt = f"""
    Write a detailed, SEO-friendly blog post about "{keyword}".
    Use the keyword naturally, add headings, and write a conclusion.
    """
    
    # This is the correct endpoint for OpenRouter
    url = "https://openrouter.ai/api/v1/chat/completions"
    
    # ✅ 2. Build the payload in the format OpenRouter expects
    payload = {
        # You must specify which model to use. Mistral 7B is a great free option.
        "model": "mistralai/mistral-7b-instruct:free", 
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }

    headers = {
        # OpenRouter also requires a custom Referer header
        "HTTP-Referer": "http://localhost:3000", # Replace with your app's URL
        "X-Title": "Your App Name", # Replace with your app's name
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    
    try: 
        # ✅ 3. Send the correctly structured 'payload'
        res = requests.post(url, headers=headers, json=payload)
        res.raise_for_status() # Raise an exception for bad status codes (like 4xx or 5xx)

        data = res.json()
        
        # ✅ 4. Parse the response from the correct location
        generated_text = data.get('choices', [{}])[0].get('message', {}).get('content')
        
        if generated_text:
            return Response({"keyword": keyword, "blogPost": generated_text.strip()})
        else:
            print("Unexpected response format:", data)
            return Response({"error": "Received an invalid format from OpenRouter"}, status=500)
            
    except HTTPError as e:
        print(f"API Error: {e.response.status_code} - {e.response.text}")
        return Response({
            "error": "Failed to get a response from the AI model.",
            "details": e.response.text
        }, status=e.response.status_code)
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return Response({"error": "An internal server error occurred."}, status=500)