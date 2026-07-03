import os
from dotenv import load_dotenv
load_dotenv()

print("Testing Document Processing Pipeline API...")
print("=" * 40)

try:
    from groq import Groq
    
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        print("❌ No API key found")
        exit(1)
    
    client = Groq(api_key=api_key)
    print("✅ Groq client created")
    
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": "Say 'API is working' in 3 words"}],
        temperature=0.1,
        max_tokens=20
    )
    
    print("✅ API call successful!")
    print(f"Response: {response.choices[0].message.content}")
    
except Exception as e:
    print(f"❌ Error: {e}")
