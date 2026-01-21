from neo4j import GraphDatabase

URI = "neo4j+s://1ad7b1dc.databases.neo4j.io"
USER = "neo4j"
PASSWORD = "DJyRr34Hd2qs_sVHMPAnRwGbt-HhE1t5sZhNQSwOLA4"

driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

def testar_queries():
    with driver.session() as session:
        print("=== TESTANDO QUERIES ===")
        
        # 1. Contar total de músicas
        result = session.run("MATCH (m:Musica) RETURN count(m) as total")
        total_musicas = result.single()["total"]
        print(f"Total de músicas no banco: {total_musicas}")
        
        # 2. Listar algumas músicas
        result = session.run("MATCH (m:Musica) RETURN m.nome AS nome LIMIT 5")
        print("\nPrimeiras 5 músicas:")
        for record in result:
            print(f"- {record['nome']}")
        
        # 3. Testar busca por "imagine"
        result = session.run("""
            MATCH (m:Musica)
            WHERE toLower(m.nome) CONTAINS toLower($q)
            RETURN m.nome AS nome
        """, {"q": "imagine"})
        
        musicas_imagine = [r["nome"] for r in result]
        print(f"\nBusca por 'imagine': {len(musicas_imagine)} resultados")
        for musica in musicas_imagine:
            print(f"- {musica}")
        
        # 4. Contar artistas
        result = session.run("MATCH (a:Artista) RETURN count(a) as total")
        total_artistas = result.single()["total"]
        print(f"\nTotal de artistas no banco: {total_artistas}")
        
        # 5. Testar busca por artista John Lennon
        result = session.run("""
            MATCH (a:Artista)-[:CANTA]->(m:Musica)
            WHERE toLower(a.nome) CONTAINS toLower($nome_artista)
            RETURN m.nome AS musica, a.nome AS artista
        """, {"nome_artista": "john lennon"})
        
        musicas_john = list(result)
        print(f"\nBusca por artista 'john lennon': {len(musicas_john)} resultados")
        for record in musicas_john:
            print(f"- {record['musica']} ({record['artista']})")
        
        # 6. Testar busca só por "lennon"
        result = session.run("""
            MATCH (a:Artista)-[:CANTA]->(m:Musica)
            WHERE toLower(a.nome) CONTAINS toLower($nome_artista)
            RETURN m.nome AS musica, a.nome AS artista
        """, {"nome_artista": "lennon"})
        
        musicas_lennon = list(result)
        print(f"\nBusca por artista 'lennon': {len(musicas_lennon)} resultados")
        for record in musicas_lennon:
            print(f"- {record['musica']} ({record['artista']})")

if __name__ == "__main__":
    testar_queries()
    driver.close()