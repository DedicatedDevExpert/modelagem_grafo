from neo4j import GraphDatabase

URI = "neo4j+s://1ad7b1dc.databases.neo4j.io"
USER = "neo4j"
PASSWORD = "DJyRr34Hd2qs_sVHMPAnRwGbt-HhE1t5sZhNQSwOLA4"

driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

def listar_musicas():
    with driver.session() as session:
        # Listar todas as músicas
        result = session.run("MATCH (m:Musica) RETURN m.nome AS nome ORDER BY m.nome")
        musicas = [record["nome"] for record in result]
        
        print("🎵 Músicas no banco:")
        for i, musica in enumerate(musicas, 1):
            print(f"{i}. {musica}")
        
        return musicas

if __name__ == "__main__":
    musicas = listar_musicas()
    driver.close()