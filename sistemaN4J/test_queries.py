from neo4j import GraphDatabase

# Conectar ao banco
driver = GraphDatabase.driver(
    "neo4j+s://1ad7b1dc.databases.neo4j.io",
    auth=("neo4j", "DJyRr34Hd2qs_sVHMPAnRwGbt-HhE1t5sZhNQSwOLA4")
)

def run_query(query, params=None):
    with driver.session() as session:
        return list(session.run(query, params or {}))

print("=== TESTE 1: Propriedades disponíveis ===")
try:
    query = "MATCH (m:Musica) RETURN keys(m) as propriedades LIMIT 1"
    result = run_query(query)
    if result:
        print("Propriedades:", result[0]["propriedades"])
    else:
        print("Nenhum resultado")
except Exception as e:
    print("Erro:", e)

print("\n=== TESTE 2: Exemplos de músicas ===")
try:
    query = "MATCH (m:Musica) RETURN m LIMIT 3"
    result = run_query(query)
    for i, record in enumerate(result):
        print(f"Música {i+1}:", dict(record["m"]))
except Exception as e:
    print("Erro:", e)

print("\n=== TESTE 3: Busca simples ===")
try:
    query = "MATCH (m:Musica) WHERE toLower(m.name) CONTAINS 'bright' RETURN m.name, m.artist LIMIT 3"
    result = run_query(query)
    for record in result:
        print(f"- {record['m.name']} por {record['m.artist']}")
except Exception as e:
    print("Erro:", e)

print("\n=== TESTE 4: Contagem total ===")
try:
    query = "MATCH (m:Musica) RETURN count(m) as total"
    result = run_query(query)
    print("Total de músicas:", result[0]["total"])
except Exception as e:
    print("Erro:", e)

driver.close()