import os
import requests
import json
import time
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Retrieve the Google Gemini API key from environment variables
API_KEY = os.getenv("GOOGLE_API_KEY")

# Check if the API key is set
if not API_KEY:
    print("Error: GOOGLE_API_KEY not found. Please set the API key in your .env file.")
    print("You can get a free key from https://aistudio.google.com/.")
    exit()

# Set the API endpoint for a free-tier Gemini model
API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash-latest:generateContent?key={API_KEY}"

# Initialize conversation messages (starting empty to allow for system instructions)
messages = []

# Initialize exponential backoff variables
backoff_time = 1  # Start with a 1-second delay
MAX_BACKOFF_TIME = 60 # Set a maximum backoff to prevent indefinite waiting

# Start a loop to interact with the user
while True:
    user_input = input("You: ")
    if user_input.lower() in ["exit", "quit"]:
        print("AI: Goodbye!")
        break

    # Append user's message to conversation history
    messages.append({"role": "user", "parts": [{"text": user_input}]})

    try:
        # Prepare the payload for the API call with the Google Search tool and system instruction
        payload = {
            "contents": messages,
            "tools": [
                {
                    "google_search": {}
                }
            ],
            "systemInstruction": {
                "parts": [{"text": "You are a helpful assistant. Use the available search tool to find real-time information like the current date, time, weather, or news."}]
            }
        }

        # Send the conversation to the model and get a response
        response = requests.post(API_URL, json=payload)
        response.raise_for_status()  # Raise an exception for bad status codes (4xx or 5xx)

        # Reset backoff time on success
        backoff_time = 1

        # Extract and print the AI's reply
        response_data = response.json()
        ai_reply = response_data['candidates'][0]['content']['parts'][0]['text']
        print("AI:", ai_reply)

        # Append AI's reply to conversation history
        messages.append({"role": "model", "parts": [{"text": ai_reply}]})

        # Small delay to prevent hitting the rate limit again too quickly
        time.sleep(2)

    except requests.exceptions.RequestException as e:
        print(f"A network error occurred: {e}")
        print("Please check your internet connection and API key.")
        
        # If it's a rate limit error, wait longer with exponential backoff
        if "429 Client Error" in str(e):
            print(f"You have been rate-limited. Waiting for {backoff_time} seconds before trying again...")
            time.sleep(backoff_time)
            
            # Double the backoff time for the next attempt
            backoff_time = min(backoff_time * 2, MAX_BACKOFF_TIME)
        
        # Remove the last user message to avoid an infinite loop of errors.
        messages.pop()
        continue

print("Session ended.")
