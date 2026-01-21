from neo4j import GraphDatabase

URI = "neo4j+s://1ad7b1dc.databases.neo4j.io"
USER = "neo4j"
PASSWORD = "DJyRr34Hd2qs_sVHMPAnRwGbt-HhE1t5sZhNQSwOLA4"
DATABASE = "neo4j"

driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD), database=DATABASE)

with driver.session() as session:
    result = session.run("RETURN 'Conectado com sucesso' AS msg")
    print(result.single()["msg"])

driver.close()
