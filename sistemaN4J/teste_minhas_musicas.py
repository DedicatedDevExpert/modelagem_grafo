#!/usr/bin/env python3
import requests
import json

API_BASE = "http://127.0.0.1:3000"
USER_ID = "Ana Silva"

def testar_minhas_musicas():
    print("TESTANDO ENDPOINT MINHAS MUSICAS")
    
    try:
        print(f"Fazendo requisicao para: {API_BASE}/minhas-musicas/{USER_ID}")
        response = requests.get(f"{API_BASE}/minhas-musicas/{USER_ID}", timeout=10)
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Tipo de dados: {type(data)}")
            print(f"Quantidade de musicas: {len(data) if isinstance(data, list) else 'N/A'}")
            
            if isinstance(data, list) and len(data) > 0:
                print("\nPrimeiras 3 musicas:")
                for i, musica in enumerate(data[:3]):
                    print(f"{i+1}. {musica.get('nome', 'N/A')} - {musica.get('artista', 'N/A')}")
            else:
                print("Nenhuma musica encontrada no historico")
        else:
            print(f"Erro HTTP: {response.text}")
            
    except Exception as e:
        print(f"Erro: {e}")

if __name__ == "__main__":
    testar_minhas_musicas()