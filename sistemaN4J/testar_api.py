import requests

def testar_api():
    try:
        # Testar se a API está rodando
        response = requests.get("http://127.0.0.1:8000/health", timeout=5)
        if response.status_code == 200:
            print("✅ API está funcionando!")
            print("Resposta:", response.json())
        else:
            print(f"❌ API retornou erro: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("❌ API não está rodando na porta 8000")
        print("Execute: uvicorn main:app --reload --host 127.0.0.1 --port 8000")
    except Exception as e:
        print(f"❌ Erro ao testar API: {e}")

if __name__ == "__main__":
    testar_api()