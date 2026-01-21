from neo4j import GraphDatabase

URI = "neo4j+s://1ad7b1dc.databases.neo4j.io"
USER = "neo4j"
PASSWORD = "DJyRr34Hd2qs_sVHMPAnRwGbt-HhE1t5sZhNQSwOLA4"

driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

def listar_artistas_e_musicas():
    with driver.session() as session:
        print("=== ARTISTAS E SUAS MÚSICAS ===")
        
        # Listar todos os artistas e suas músicas
        result = session.run("""
            MATCH (a:Artista)-[:CANTA]->(m:Musica)
            RETURN a.nome AS artista, collect(m.nome) AS musicas
            ORDER BY a.nome
        """)
        
        for record in result:
            artista = record["artista"]
            musicas = record["musicas"]
            print(f"\n🎤 {artista} ({len(musicas)} músicas):")
            for musica in musicas:
                print(f"   - {musica}")
        
        print("\n=== TESTE DE BUSCAS ===")
        
        # Testar busca por cada artista
        artistas_para_testar = ["queen", "beatles", "pink floyd", "led zeppelin"]
        
        for artista_teste in artistas_para_testar:
            result = session.run("""
                MATCH (a:Artista)-[:CANTA]->(m:Musica)
                WHERE toLower(a.nome) CONTAINS toLower($nome_artista)
                RETURN m.nome AS musica, a.nome AS artista
            """, {"nome_artista": artista_teste})
            
            resultados = list(result)
            print(f"\nBusca por '{artista_teste}': {len(resultados)} resultados")
            for r in resultados:
                print(f"   - {r['musica']} ({r['artista']})")

if __name__ == "__main__":
    listar_artistas_e_musicas()
    driver.close()