#!/usr/bin/env python3
import requests
import json
import time

API_BASE = "http://127.0.0.1:3000"
USER_ID = "Ana Silva"

def testar_fluxo_completo():
    print("🎵 TESTANDO FLUXO COMPLETO - MINHAS MÚSICAS")
    
    # 1. Verificar se API está online
    print("\n1. Testando conexão...")
    try:
        response = requests.get(f"{API_BASE}/health", timeout=5)
        if response.status_code == 200:
            print("✅ API online")
        else:
            print("❌ API offline")
            return
    except:
        print("❌ Não foi possível conectar com a API")
        return
    
    # 2. Verificar minhas músicas (antes)
    print("\n2. Verificando minhas músicas (antes)...")
    try:
        response = requests.get(f"{API_BASE}/minhas-musicas/{USER_ID}")
        if response.status_code == 200:
            musicas_antes = response.json()
            print(f"📊 Músicas no histórico: {len(musicas_antes)}")
        else:
            print(f"❌ Erro: {response.status_code}")
            musicas_antes = []
    except Exception as e:
        print(f"❌ Erro: {e}")
        musicas_antes = []
    
    # 3. Simular tocar uma música
    print("\n3. Simulando tocar música 'Yellow' do Coldplay...")
    try:
        response = requests.post(f"{API_BASE}/escutar/{USER_ID}/Yellow?artista=Coldplay")
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("✅ Música adicionada ao histórico")
            else:
                print(f"⚠️ Falha: {result.get('message', 'Erro desconhecido')}")
        else:
            print(f"❌ Erro HTTP: {response.status_code}")
    except Exception as e:
        print(f"❌ Erro: {e}")
    
    # 4. Aguardar um pouco
    print("\n4. Aguardando...")
    time.sleep(2)
    
    # 5. Verificar minhas músicas (depois)
    print("\n5. Verificando minhas músicas (depois)...")
    try:
        response = requests.get(f"{API_BASE}/minhas-musicas/{USER_ID}")
        if response.status_code == 200:
            musicas_depois = response.json()
            print(f"📊 Músicas no histórico: {len(musicas_depois)}")
            
            if len(musicas_depois) > len(musicas_antes):
                print("✅ Nova música foi adicionada!")
                print(f"🎵 Última música: {musicas_depois[0]['nome']} - {musicas_depois[0]['artista']}")
            else:
                print("⚠️ Nenhuma música nova foi adicionada")
                
        else:
            print(f"❌ Erro: {response.status_code}")
    except Exception as e:
        print(f"❌ Erro: {e}")
    
    print("\n✅ TESTE CONCLUÍDO")

if __name__ == "__main__":
    testar_fluxo_completo()