"""
Quick test script to verify Ollama is working.
Run this AFTER you've installed Ollama and pulled a model.
"""
import requests
import json

def test_ollama():
    print("🔍 Testing Ollama connection...")
    print("-" * 50)
    
    ollama_url = "http://localhost:11434"
    
    # Test 1: Check if Ollama is running
    try:
        response = requests.get(f"{ollama_url}/api/tags", timeout=5)
        if response.status_code == 200:
            print("✅ Ollama server is running!")
            models = response.json().get('models', [])
            if models:
                print(f"\n📦 Available models:")
                for model in models:
                    print(f"   - {model['name']}")
            else:
                print("\n⚠️  No models found! Please run: ollama pull llama3.2")
                return
        else:
            print(f"❌ Ollama returned status code: {response.status_code}")
            return
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to Ollama!")
        print("\n💡 Solutions:")
        print("   1. Install Ollama: https://ollama.ai")
        print("   2. Start Ollama: ollama serve")
        print("   3. Try again")
        return
    except Exception as e:
        print(f"❌ Error: {e}")
        return
    
    # Test 2: Try a simple query
    print(f"\n🤖 Testing AI response with 'llama3.2'...")
    try:
        response = requests.post(
            f"{ollama_url}/api/generate",
            json={
                "model": "llama3.2",
                "prompt": "In 10 words or less, what is an automotive workshop?",
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "num_predict": 50
                }
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            answer = result.get('response', '')
            print(f"\n✅ AI Response: {answer.strip()}")
            print(f"\n🎉 SUCCESS! Ollama is working perfectly!")
            print("\n📝 Your Workshop Manager is ready to use FREE AI!")
        else:
            print(f"❌ Query failed with status: {response.status_code}")
            if response.status_code == 404:
                print("\n⚠️  Model 'llama3.2' not found!")
                print("   Run: ollama pull llama3.2")
    except Exception as e:
        print(f"❌ Query error: {e}")

if __name__ == "__main__":
    test_ollama()
