from neo4j import GraphDatabase

# Conexão Neo4j Aura
driver = GraphDatabase.driver("neo4j+s://1ad7b1dc.databases.neo4j.io", auth=("neo4j", "DJyRr34Hd2qs_sVHMPAnRwGbt-HhE1t5sZhNQSwOLA4"))

def verificar_banco():
    session = driver.session()
    try:
        print("VERIFICANDO ESTADO DO BANCO NEO4J")
        
        # 1. Verificar se usuário Ana Silva existe
        print("\n1. Verificando usuario Ana Silva...")
        result = session.run("MATCH (u:Usuario {nome: 'Ana Silva'}) RETURN u")
        usuario = result.single()
        if usuario:
            print("Usuario Ana Silva encontrado")
        else:
            print("Usuario Ana Silva nao encontrado - criando...")
            session.run("CREATE (u:Usuario {nome: 'Ana Silva'})")
            print("Usuario Ana Silva criado")
        
        # 2. Verificar músicas disponíveis
        print("\n2. Verificando musicas disponiveis...")
        result = session.run("MATCH (m:Musica) WHERE m.name IS NOT NULL RETURN count(m) as total")
        total = result.single()['total']
        print(f"Total de musicas: {total}")
        
        # 3. Mostrar algumas músicas de exemplo
        print("\n3. Musicas de exemplo:")
        result = session.run("MATCH (m:Musica) WHERE m.name IS NOT NULL RETURN m.name, m.artist LIMIT 5")
        for record in result:
            print(f"Musica: {record['m.name']} - {record['m.artist']}")
        
        # 4. Verificar relacionamentos ESCUTOU existentes
        print("\n4. Verificando historico de Ana Silva...")
        result = session.run(
            "MATCH (u:Usuario {nome: 'Ana Silva'})-[r:ESCUTOU]->(m:Musica) "
            "RETURN count(r) as total"
        )
        total_escutadas = result.single()['total']
        print(f"Musicas ja escutadas por Ana Silva: {total_escutadas}")
        
        if total_escutadas > 0:
            print("\n5. Ultimas musicas escutadas:")
            result = session.run(
                "MATCH (u:Usuario {nome: 'Ana Silva'})-[r:ESCUTOU]->(m:Musica) "
                "RETURN m.name, m.artist ORDER BY r.timestamp DESC LIMIT 3"
            )
            for record in result:
                print(f"Musica: {record['m.name']} - {record['m.artist']}")
        
    except Exception as e:
        print(f"Erro: {e}")
    finally:
        session.close()
        driver.close()

if __name__ == "__main__":
    verificar_banco()