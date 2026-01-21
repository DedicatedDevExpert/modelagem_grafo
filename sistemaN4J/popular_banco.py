from neo4j import GraphDatabase

# Conectar ao Neo4j Aura
driver = GraphDatabase.driver("neo4j+s://1ad7b1dc.databases.neo4j.io", auth=("neo4j", "DJyRr34Hd2qs_sVHMPAnRwGbt-HhE1t5sZhNQSwOLA4"))

def criar_dados():
    with driver.session() as session:
        # Verificar se Ana Silva existe
        result = session.run("MATCH (u:Usuario {nome: 'Ana Silva'}) RETURN u")
        if result.single():
            print("Ana Silva já existe no banco!")
        else:
            print("Ana Silva não encontrada")
            return
        
        # Criar artistas (se não existirem)
        print("Verificando artistas...")
        session.run("MERGE (a:Artista {nome: 'Adele'})")
        session.run("MERGE (a:Artista {nome: 'Ed Sheeran'})")
        session.run("MERGE (a:Artista {nome: 'Taylor Swift'})")
        
        # Criar músicas (se não existirem)
        print("Verificando músicas...")
        session.run("MERGE (m:Musica {id: '1', nome: 'Hello', preview_url: 'https://p.scdn.co/mp3-preview/123'})")
        session.run("MERGE (m:Musica {id: '2', nome: 'Shape of You', preview_url: 'https://p.scdn.co/mp3-preview/456'})")
        session.run("MERGE (m:Musica {id: '3', nome: 'Anti-Hero', preview_url: 'https://p.scdn.co/mp3-preview/789'})")
        
        # Conectar músicas aos artistas (se não conectadas)
        print("Conectando músicas aos artistas...")
        session.run("""
            MATCH (m:Musica {id: '1'}), (a:Artista {nome: 'Adele'})
            MERGE (m)-[:CANTADA_POR]->(a)
        """)
        session.run("""
            MATCH (m:Musica {id: '2'}), (a:Artista {nome: 'Ed Sheeran'})
            MERGE (m)-[:CANTADA_POR]->(a)
        """)
        session.run("""
            MATCH (m:Musica {id: '3'}), (a:Artista {nome: 'Taylor Swift'})
            MERGE (m)-[:CANTADA_POR]->(a)
        """)
        
        # Ana Silva escutou algumas músicas (se não escutou)
        print("Criando histórico de escuta...")
        session.run("""
            MATCH (u:Usuario {nome: 'Ana Silva'}), (m:Musica {id: '1'})
            MERGE (u)-[:ESCUTOU {timestamp: datetime()}]->(m)
        """)
        session.run("""
            MATCH (u:Usuario {nome: 'Ana Silva'}), (m:Musica {id: '2'})
            MERGE (u)-[:ESCUTOU {timestamp: datetime()}]->(m)
        """)
        
        print("Dados verificados/criados com sucesso!")
        
        # Verificar dados
        result = session.run("MATCH (u:Usuario {nome: 'Ana Silva'})-[:ESCUTOU]->(m) RETURN count(m) as total")
        total = result.single()['total']
        print(f"Ana Silva tem {total} músicas no histórico")

if __name__ == "__main__":
    criar_dados()
    driver.close()