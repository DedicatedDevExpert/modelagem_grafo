from neo4j import GraphDatabase
import socket

def test_connection():
    # Testar se a porta está aberta
    print("🔍 Testando conectividade...")
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)
        result = sock.connect_ex(('127.0.0.1', 7687))
        sock.close()
        if result == 0:
            print("✅ Porta 7687 está aberta")
        else:
            print("❌ Porta 7687 não está acessível")
            return
    except Exception as e:
        print(f"❌ Erro ao testar porta: {e}")
        return

    # Testar diferentes combinações
    configs = [
        ("neo4j://127.0.0.1:7687", "neo4j", "123456"),
        ("neo4j://127.0.0.1:7687", "neo4j", "KmG2yc10*"),
        ("neo4j://127.0.0.1:7687", "neo4j", "b63ef8e5-5dd8-4353-8896-5f56c0ddb765"),
        ("bolt://127.0.0.1:7687", "neo4j", "123456"),
        ("bolt://127.0.0.1:7687", "neo4j", "KmG2yc10*"),
        ("neo4j://localhost:7687", "neo4j", "123456"),
    ]
    
    for uri, user, password in configs:
        print(f"\n🧪 Testando: {uri} com senha: {password[:3]}...")
        try:
            driver = GraphDatabase.driver(uri, auth=(user, password))
            with driver.session() as session:
                result = session.run("RETURN 'Conectado!' AS msg")
                print(f"✅ SUCESSO! URI: {uri}, Senha: {password}")
                driver.close()
                return uri, user, password
        except Exception as e:
            print(f"❌ Falhou: {str(e)[:100]}...")
            
    print("\n❌ Nenhuma configuração funcionou!")
    print("\n💡 Verifique no Neo4j Desktop:")
    print("1. Se o banco está rodando (botão Start)")
    print("2. A senha correta em Settings")
    print("3. Se não há firewall bloqueando")

if __name__ == "__main__":
    test_connection()