#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para testar se o relacionamento ESCUTOU está sendo criado corretamente
"""

import requests
import json
import sys

# Configurar encoding para Windows
if sys.platform == "win32":
    import codecs
    sys.stdout = codecs.getwriter("utf-8")(sys.stdout.detach())
    sys.stderr = codecs.getwriter("utf-8")(sys.stderr.detach())

API_BASE = "http://localhost:3000"
USER_ID = "Ana Silva"

def test_escutar_musica():
    """Testa adicionar uma música ao histórico"""
    print("=== TESTE: ESCUTAR MÚSICA ===")
    
    # Primeiro, buscar uma música que existe no banco
    print("1. Buscando música 'Clocks'...")
    response = requests.get(f"{API_BASE}/buscar?musica=Clocks")
    
    if response.status_code == 200:
        musicas = response.json()
        if musicas:
            musica = musicas[0]
            print(f"   Musica encontrada: {musica['nome']} - {musica['artista']}")
            
            # Agora tentar "escutar" esta musica
            print(f"2. Adicionando '{musica['nome']}' ao historico de '{USER_ID}'...")
            
            escutar_url = f"{API_BASE}/escutar/{USER_ID}/{musica['nome']}"
            if musica.get('artista'):
                escutar_url += f"?artista={musica['artista']}"
            
            response = requests.post(escutar_url)
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    print("   OK Musica adicionada com sucesso!")
                    return True
                else:
                    print(f"   ERRO: {result.get('message', 'Erro desconhecido')}")
            else:
                print(f"   ERRO HTTP {response.status_code}: {response.text}")
        else:
            print("   ERRO Nenhuma musica encontrada")
    else:
        print(f"   ✗ Erro na busca: {response.status_code}")
    
    return False

def test_minhas_musicas():
    """Testa buscar o histórico do usuário"""
    print("\n=== TESTE: MINHAS MÚSICAS ===")
    
    response = requests.get(f"{API_BASE}/minhas-musicas/{USER_ID}")
    
    if response.status_code == 200:
        musicas = response.json()
        print(f"Historico encontrado: {len(musicas)} musicas")
        
        for i, musica in enumerate(musicas[:3]):  # Mostrar apenas as 3 primeiras
            vezes = musica.get('vezes', 'N/A')
            timestamp = musica.get('timestamp', 'N/A')
            print(f"   {i+1}. {musica['nome']} - {musica['artista']} (escutada {vezes} vezes)")
            if timestamp != 'N/A':
                print(f"      Ultima vez: {timestamp}")
        
        return len(musicas) > 0
    else:
        print(f"ERRO HTTP {response.status_code}: {response.text}")
        return False

def test_health():
    """Testa se a API está funcionando"""
    print("=== TESTE: HEALTH CHECK ===")
    
    try:
        response = requests.get(f"{API_BASE}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"OK API funcionando: {data.get('message', 'OK')}")
            return True
        else:
            print(f"ERRO API retornou status {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"ERRO de conexao: {e}")
    
    return False

def main():
    print("TESTE DO SISTEMA DE HISTÓRICO MUSICAL")
    print("=" * 50)
    
    # Teste 1: Verificar se API esta online
    if not test_health():
        print("\nERRO API nao esta funcionando. Verifique se o servidor esta rodando.")
        return
    
    # Teste 2: Adicionar musica ao historico
    if test_escutar_musica():
        print("\nOK Musica adicionada com sucesso!")
        
        # Teste 3: Verificar se aparece no historico
        if test_minhas_musicas():
            print("\nSUCESSO! O sistema esta funcionando corretamente.")
        else:
            print("\nAVISO Musica foi adicionada mas nao aparece no historico.")
    else:
        print("\nERRO Falha ao adicionar musica ao historico.")
        
        # Mesmo assim, testar o historico
        print("\nVerificando historico atual...")
        test_minhas_musicas()

if __name__ == "__main__":
    main()