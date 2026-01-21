from neo4j import GraphDatabase

driver = GraphDatabase.driver("neo4j+s://1ad7b1dc.databases.neo4j.io", auth=("neo4j", "DJyRr34Hd2qs_sVHMPAnRwGbt-HhE1t5sZhNQSwOLA4"))

def verificar_dados():
    with driver.session() as session:
        # Verificar usuários
        print("=== USUÁRIOS ===")
        result = session.run("MATCH (u:Usuario) RETURN u.nome as nome LIMIT 10")
        for record in result:
            print(f"Usuário: {record['nome']}")
        
        # Verificar músicas
        print("\n=== MÚSICAS ===")
        result = session.run("MATCH (m:Musica) RETURN m.nome as nome, m.id as id LIMIT 10")
        for record in result:
            print(f"Música: {record['nome']} (ID: {record['id']})")
        
        # Verificar artistas
        print("\n=== ARTISTAS ===")
        result = session.run("MATCH (a:Artista) RETURN a.nome as nome LIMIT 10")
        for record in result:
            print(f"Artista: {record['nome']}")
        
        # Verificar relacionamentos ESCUTOU
        print("\n=== RELACIONAMENTOS ESCUTOU ===")
        result = session.run("MATCH (u:Usuario)-[r:ESCUTOU]->(m:Musica) RETURN u.nome as usuario, m.nome as musica LIMIT 10")
        for record in result:
            print(f"{record['usuario']} escutou {record['musica']}")
        
        # Verificar Ana Silva especificamente
        print("\n=== ANA SILVA ===")
        result = session.run("MATCH (u:Usuario {nome: 'Ana Silva'})-[r:ESCUTOU]->(m:Musica)-[:CANTADA_POR]->(a:Artista) RETURN m.nome as musica, a.nome as artista LIMIT 5")
        count = 0
        for record in result:
            print(f"Ana Silva escutou: {record['musica']} - {record['artista']}")
            count += 1
        print(f"Total encontrado: {count}")

if __name__ == "__main__":
    verificar_dados()
    driver.close()