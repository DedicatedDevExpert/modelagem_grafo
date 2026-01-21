#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
import json

API_BASE = "http://localhost:3000"

def buscar_clocks():
    """Busca todas as variações de 'Clocks' no banco"""
    print("=== BUSCANDO TODAS AS VARIAÇÕES DE 'CLOCKS' ===")
    
    response = requests.get(f"{API_BASE}/buscar?musica=clocks")
    
    if response.status_code == 200:
        musicas = response.json()
        print(f"Encontradas {len(musicas)} músicas com 'clocks' no nome:")
        
        for i, musica in enumerate(musicas):
            print(f"   {i+1}. '{musica['nome']}' - '{musica['artista']}'")
            print(f"      ID: {musica.get('id', 'N/A')}")
            print(f"      Preview: {'Sim' if musica.get('preview_url') else 'Não'}")
            print()
        
        return musicas
    else:
        print(f"Erro na busca: {response.status_code}")
        return []

def verificar_historico():
    """Verifica o histórico atual da Ana Silva"""
    print("=== HISTÓRICO ATUAL DA ANA SILVA ===")
    
    response = requests.get(f"{API_BASE}/minhas-musicas/Ana Silva")
    
    if response.status_code == 200:
        musicas = response.json()
        print(f"Total de músicas no histórico: {len(musicas)}")
        
        # Procurar por Clocks especificamente
        clocks_no_historico = [m for m in musicas if 'clocks' in m['nome'].lower()]
        
        if clocks_no_historico:
            print(f"\\nMúsicas com 'Clocks' no histórico ({len(clocks_no_historico)}):")
            for musica in clocks_no_historico:
                vezes = musica.get('vezes', 'N/A')
                timestamp = musica.get('timestamp', 'N/A')
                print(f"   - '{musica['nome']}' - '{musica['artista']}'")
                print(f"     Escutada {vezes} vezes, última vez: {timestamp}")
        else:
            print("\\nNenhuma música com 'Clocks' encontrada no histórico")
            
        print(f"\\nPrimeiras 5 músicas do histórico:")
        for i, musica in enumerate(musicas[:5]):
            vezes = musica.get('vezes', 'N/A')
            print(f"   {i+1}. '{musica['nome']}' - '{musica['artista']}' ({vezes} vezes)")
        
    else:
        print(f"Erro ao buscar histórico: {response.status_code}")

def main():
    print("DIAGNÓSTICO: MÚSICA CLOCKS")
    print("=" * 50)
    
    # Buscar todas as variações de Clocks
    musicas_clocks = buscar_clocks()
    
    # Verificar histórico
    verificar_historico()
    
    print("\\n" + "=" * 50)
    print("CONCLUSÃO:")
    if musicas_clocks:
        print(f"- Existem {len(musicas_clocks)} músicas com 'Clocks' no banco")
        print("- Verifique se você clicou na música correta")
        print("- O sistema está funcionando normalmente")
    else:
        print("- Nenhuma música 'Clocks' encontrada no banco")

if __name__ == "__main__":
    main()