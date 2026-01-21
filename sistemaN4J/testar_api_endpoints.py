import requests
import json

API_URL = "http://127.0.0.1:8000"

def testar_endpoint(endpoint, descricao):
    try:
        response = requests.get(f"{API_URL}{endpoint}", timeout=5)
        print(f"OK {descricao}: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Resposta: {json.dumps(data, indent=2)[:200]}...")
        else:
            print(f"   Erro: {response.text}")
        return True
    except requests.exceptions.ConnectionError:
        print(f"ERRO {descricao}: Conexao recusada")
        return False
    except requests.exceptions.Timeout:
        print(f"TIMEOUT {descricao}: Timeout")
        return False
    except Exception as e:
        print(f"ERRO {descricao}: {str(e)}")
        return False

print("Testando API endpoints...")
print("=" * 50)

# Testar endpoints principais
testar_endpoint("/health", "Health Check")
testar_endpoint("/recomendar/123", "Recomendacoes")
testar_endpoint("/buscar?q=imagine", "Busca de Musica")
testar_endpoint("/minhas-musicas/123", "Minhas Musicas")
testar_endpoint("/play/imagine", "Play Musica")