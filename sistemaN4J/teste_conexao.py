from neo4j import GraphDatabase
import traceback

# Testar conexão
try:
    print("Testando conexão com Neo4j Aura...")
    driver = GraphDatabase.driver("neo4j+s://1ad7b1dc.databases.neo4j.io", auth=("neo4j", "DJyRr34Hd2qs_sVHMPAnRwGbt-HhE1t5sZhNQSwOLA4"))
    
    with driver.session() as session:
        result = session.run("RETURN 1 as test")
        record = result.single()
        print(f"✅ Conexão OK! Resultado: {record['test']}")
        
        # Testar se Ana Silva existe
        result = session.run("MATCH (u:Usuario {nome: 'Ana Silva'}) RETURN count(u) as total")
        count = result.single()['total']
        print(f"✅ Ana Silva encontrada: {count} usuário(s)")
        
        # Testar músicas da Ana Silva
        result = session.run("MATCH (u:Usuario {nome: 'Ana Silva'})-[:ESCUTOU]->(m:Musica) RETURN count(m) as total")
        count = result.single()['total']
        print(f"✅ Músicas da Ana Silva: {count}")
        
    driver.close()
    print("✅ Teste concluído com sucesso!")
    
except Exception as e:
    print(f"❌ Erro na conexão: {e}")
    traceback.print_exc()