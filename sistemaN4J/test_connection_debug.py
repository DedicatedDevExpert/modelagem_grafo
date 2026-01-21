from neo4j import GraphDatabase
import traceback

URI = "neo4j+s://1ad7b1dc.databases.neo4j.io"
USER = "neo4j"
PASSWORD = "DJyRr34Hd2qs_sVHMPAnRwGbt-HhE1t5sZhNQSwOLA4"

# Para Neo4j Aura, geralmente não é necessário especificar o database
try:
    print("Tentando conectar ao Neo4j Aura...")
    driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

    with driver.session() as session:
        result = session.run("RETURN 'Conectado com sucesso' AS msg")
        msg = result.single()["msg"]
        print(f"SUCCESS: {msg}")

    driver.close()
    print("Conexão fechada com sucesso.")

except Exception as e:
    print(f"ERROR: {str(e)}")
    print("Traceback completo:")
    traceback.print_exc()

# Tentar também com database especificado
try:
    print("\nTentando conectar com database especificado...")
    driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD), database="neo4j")

    with driver.session() as session:
        result = session.run("RETURN 'Conectado com sucesso (com database)' AS msg")
        msg = result.single()["msg"]
        print(f"SUCCESS: {msg}")

    driver.close()
    print("Conexão fechada com sucesso.")

except Exception as e:
    print(f"ERROR (com database): {str(e)}")
    print("Traceback completo:")
    traceback.print_exc()
