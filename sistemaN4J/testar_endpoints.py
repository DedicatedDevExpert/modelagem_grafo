#!/usr/bin/env python3
import requests
import json

API_BASE = "http://127.0.0.1:3000"
USER_ID = "Ana Silva"

def testar_endpoint(nome, url):
    print(f"\n=== TESTANDO {nome} ===")
    print(f"URL: {url}")
    try:
        response = requests.get(url, timeout=5)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Dados recebidos: {len(data) if isinstance(data, list) else 'objeto'}")
            if isinstance(data, list) and len(data) > 0:
                print(f"Primeiro item: {data[0]}")
            elif isinstance(data, dict):
                print(f"Chaves: {list(data.keys())}")
        else:
            print(f"Erro: {response.text}")
    except Exception as e:
        print(f"ERRO: {e}")

if __name__ == "__main__":
    print("🧪 TESTANDO ENDPOINTS DA API")
    
    # Testar health
    testar_endpoint("HEALTH", f"{API_BASE}/health")
    
    # Testar minhas músicas
    testar_endpoint("MINHAS MÚSICAS", f"{API_BASE}/minhas-musicas/{USER_ID}")
    
    # Testar recomendações
    testar_endpoint("RECOMENDAÇÕES", f"{API_BASE}/recomendacoes/{USER_ID}")
    
    # Testar busca
    testar_endpoint("BUSCA", f"{API_BASE}/buscar?musica=yellow")
    
    # Testar artista
    testar_endpoint("ARTISTA", f"{API_BASE}/artista/coldplay/musicas")
    
    print("\n✅ TESTE CONCLUÍDO")