from neo4j import GraphDatabase, exceptions
import time
import socket

# Credenciais fornecidas
URI = "neo4j+s://1ad7b1dc.databases.neo4j.io"
USER = "neo4j"
PASSWORD = "DJyRr34Hd2qs_sVHMPAnRwGbt-HhE1t5sZhNQSwOLA4"

def test_basic_connectivity():
    """Testa conectividade básica com o host"""
    try:
        host = URI.replace("neo4j+s://", "").split(":")[0]
        print(f"🔍 Testando conectividade com {host}...")

        # Testar conexão TCP na porta 7687 (Neo4j)
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10)
        result = sock.connect_ex((host, 7687))
        sock.close()

        if result == 0:
            print("✅ Conectividade TCP OK")
            return True
        else:
            print("❌ Falha na conectividade TCP")
            return False
    except Exception as e:
        print(f"❌ Erro na conectividade: {e}")
        return False

def test_neo4j_connection(uri, user, password, database=None):
    """Testa conexão específica com Neo4j"""
    try:
        print(f"🔍 Testando conexão Neo4j: {uri}")

        if database:
            driver = GraphDatabase.driver(uri, auth=(user, password), database=database)
            print("   (usando database específico)")
        else:
            driver = GraphDatabase.driver(uri, auth=(user, password))
            print("   (sem database específico)")

        # Testar a conexão
        with driver.session() as session:
            result = session.run("RETURN 'Conectado com sucesso!' AS msg, timestamp() AS ts")
            record = result.single()
            print(f"✅ SUCESSO: {record['msg']}")
            print(f"   Timestamp: {record['ts']}")

        driver.close()
        return True

    except exceptions.AuthError as e:
        print(f"❌ ERRO DE AUTENTICAÇÃO: {e}")
        print("   Verifique usuário e senha")
        return False
    except exceptions.ServiceUnavailable as e:
        print(f"❌ SERVIÇO INDISPONÍVEL: {e}")
        print("   Instância pode não estar inicializada ou URI incorreta")
        return False
    except exceptions.ConfigurationError as e:
        print(f"❌ ERRO DE CONFIGURAÇÃO: {e}")
        return False
    except Exception as e:
        print(f"❌ ERRO DESCONHECIDO: {e}")
        return False

def main():
    print("🚀 DIAGNÓSTICO DE CONEXÃO NEO4J AURA")
    print("=" * 50)

    # Aguardar inicialização (como recomendado)
    print("⏳ Aguardando 60 segundos para inicialização da instância...")
    time.sleep(60)

    # Teste 1: Conectividade básica
    if not test_basic_connectivity():
        print("\n❌ PROBLEMA: Não consegue conectar ao host")
        print("   Verifique:")
        print("   - Conexão com internet")
        print("   - Firewall/proxy")
        print("   - URI correta")
        return

    print()

    # Teste 2: Conexão sem database (recomendado para Aura)
    print("🔍 TESTE 1: Conexão sem especificar database")
    success1 = test_neo4j_connection(URI, USER, PASSWORD)

    print()

    # Teste 3: Conexão com database especificado
    print("🔍 TESTE 2: Conexão com database='neo4j'")
    success2 = test_neo4j_connection(URI, USER, PASSWORD, "neo4j")

    print()
    print("=" * 50)

    if success1 or success2:
        print("✅ CONEXÃO FUNCIONANDO!")
        print("   Use as credenciais fornecidas no seu código")
        if success1:
            print("   ✅ Funciona sem especificar database")
        if success2:
            print("   ✅ Funciona com database='neo4j'")
    else:
        print("❌ CONEXÃO FALHANDO")
        print("   Possíveis causas:")
        print("   1. Instância ainda inicializando (aguarde mais)")
        print("   2. Credenciais incorretas")
        print("   3. URI incorreta")
        print("   4. Problemas de rede/firewall")
        print("   5. Instância pausada no Neo4j Aura")

        print("\n🔧 SOLUÇÕES:")
        print("   - Verifique credenciais no console.neo4j.io")
        print("   - Confirme se a instância está ativa")
        print("   - Teste com uma instância local se possível")

if __name__ == "__main__":
    main()
