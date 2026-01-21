from neo4j import GraphDatabase

URI = "neo4j+s://1ad7b1dc.databases.neo4j.io"
USER = "neo4j"
PASSWORD = "DJyRr34Hd2qs_sVHMPAnRwGbt-HhE1t5sZhNQSwOLA4"

driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

def criar_grafo_completo():
    with driver.session() as session:
        # Limpar dados existentes
        session.run("MATCH (n) DETACH DELETE n")
        
        # Criar usuários
        session.run("""
        CREATE (u1:Usuario {id: 123, nome: 'Marco', idade: 25})
        CREATE (u2:Usuario {id: 124, nome: 'Ana', idade: 30})
        CREATE (u3:Usuario {id: 125, nome: 'João', idade: 28})
        CREATE (u4:Usuario {id: 126, nome: 'Maria', idade: 22})
        """)
        
        # Criar gêneros
        session.run("""
        CREATE (g1:Genero {nome: 'Rock'})
        CREATE (g2:Genero {nome: 'Pop'})
        CREATE (g3:Genero {nome: 'Classic Rock'})
        CREATE (g4:Genero {nome: 'Alternative Rock'})
        """)
        
        # Criar artistas
        session.run("""
        CREATE (a1:Artista {nome: 'Queen', pais: 'Reino Unido'})
        CREATE (a2:Artista {nome: 'The Beatles', pais: 'Reino Unido'})
        CREATE (a3:Artista {nome: 'Led Zeppelin', pais: 'Reino Unido'})
        CREATE (a4:Artista {nome: 'Pink Floyd', pais: 'Reino Unido'})
        CREATE (a5:Artista {nome: 'Eagles', pais: 'Estados Unidos'})
        """)
        
        # Criar músicas
        session.run("""
        CREATE (m1:Musica {nome: 'Bohemian Rhapsody', duracao: 355, ano: 1975})
        CREATE (m2:Musica {nome: 'We Will Rock You', duracao: 122, ano: 1977})
        CREATE (m3:Musica {nome: 'Imagine', duracao: 183, ano: 1971})
        CREATE (m4:Musica {nome: 'Hey Jude', duracao: 431, ano: 1968})
        CREATE (m5:Musica {nome: 'Stairway to Heaven', duracao: 482, ano: 1971})
        CREATE (m6:Musica {nome: 'Hotel California', duracao: 391, ano: 1976})
        CREATE (m7:Musica {nome: 'Wish You Were Here', duracao: 334, ano: 1975})
        CREATE (m8:Musica {nome: 'Another Brick in the Wall', duracao: 238, ano: 1979})
        """)
        
        # Relacionar artistas com músicas (CANTA)
        session.run("""
        MATCH (a1:Artista {nome: 'Queen'}), (m1:Musica {nome: 'Bohemian Rhapsody'}), (m2:Musica {nome: 'We Will Rock You'})
        CREATE (a1)-[:CANTA]->(m1), (a1)-[:CANTA]->(m2)
        """)
        
        session.run("""
        MATCH (a2:Artista {nome: 'The Beatles'}), (m3:Musica {nome: 'Imagine'}), (m4:Musica {nome: 'Hey Jude'})
        CREATE (a2)-[:CANTA]->(m4)
        """)
        
        session.run("""
        MATCH (a3:Artista {nome: 'Led Zeppelin'}), (m5:Musica {nome: 'Stairway to Heaven'})
        CREATE (a3)-[:CANTA]->(m5)
        """)
        
        session.run("""
        MATCH (a5:Artista {nome: 'Eagles'}), (m6:Musica {nome: 'Hotel California'})
        CREATE (a5)-[:CANTA]->(m6)
        """)
        
        session.run("""
        MATCH (a4:Artista {nome: 'Pink Floyd'}), (m7:Musica {nome: 'Wish You Were Here'}), (m8:Musica {nome: 'Another Brick in the Wall'})
        CREATE (a4)-[:CANTA]->(m7), (a4)-[:CANTA]->(m8)
        """)
        
        # Relacionar músicas com gêneros (PERTENCE_A)
        session.run("""
        MATCH (m1:Musica {nome: 'Bohemian Rhapsody'}), (g3:Genero {nome: 'Classic Rock'})
        MATCH (m2:Musica {nome: 'We Will Rock You'}), (g1:Genero {nome: 'Rock'})
        MATCH (m3:Musica {nome: 'Imagine'}), (g2:Genero {nome: 'Pop'})
        MATCH (m4:Musica {nome: 'Hey Jude'}), (g2:Genero {nome: 'Pop'})
        MATCH (m5:Musica {nome: 'Stairway to Heaven'}), (g3:Genero {nome: 'Classic Rock'})
        MATCH (m6:Musica {nome: 'Hotel California'}), (g3:Genero {nome: 'Classic Rock'})
        MATCH (m7:Musica {nome: 'Wish You Were Here'}), (g4:Genero {nome: 'Alternative Rock'})
        MATCH (m8:Musica {nome: 'Another Brick in the Wall'}), (g4:Genero {nome: 'Alternative Rock'})
        CREATE (m1)-[:PERTENCE_A]->(g3), (m2)-[:PERTENCE_A]->(g1), (m3)-[:PERTENCE_A]->(g2)
        CREATE (m4)-[:PERTENCE_A]->(g2), (m5)-[:PERTENCE_A]->(g3), (m6)-[:PERTENCE_A]->(g3)
        CREATE (m7)-[:PERTENCE_A]->(g4), (m8)-[:PERTENCE_A]->(g4)
        """)
        
        # Criar relacionamentos de escuta (ESCUTA)
        session.run("""
        MATCH (u1:Usuario {id: 123}), (m1:Musica {nome: 'Bohemian Rhapsody'}), (m3:Musica {nome: 'Imagine'}), (m5:Musica {nome: 'Stairway to Heaven'})
        CREATE (u1)-[:ESCUTA {vezes: 15, ultima_vez: '2024-01-15'}]->(m1)
        CREATE (u1)-[:ESCUTA {vezes: 8, ultima_vez: '2024-01-10'}]->(m3)
        CREATE (u1)-[:ESCUTA {vezes: 12, ultima_vez: '2024-01-12'}]->(m5)
        """)
        
        session.run("""
        MATCH (u2:Usuario {id: 124}), (m1:Musica {nome: 'Bohemian Rhapsody'}), (m6:Musica {nome: 'Hotel California'}), (m7:Musica {nome: 'Wish You Were Here'})
        CREATE (u2)-[:ESCUTA {vezes: 20, ultima_vez: '2024-01-14'}]->(m1)
        CREATE (u2)-[:ESCUTA {vezes: 10, ultima_vez: '2024-01-11'}]->(m6)
        CREATE (u2)-[:ESCUTA {vezes: 5, ultima_vez: '2024-01-08'}]->(m7)
        """)
        
        session.run("""
        MATCH (u3:Usuario {id: 125}), (m2:Musica {nome: 'We Will Rock You'}), (m4:Musica {nome: 'Hey Jude'}), (m8:Musica {nome: 'Another Brick in the Wall'})
        CREATE (u3)-[:ESCUTA {vezes: 7, ultima_vez: '2024-01-13'}]->(m2)
        CREATE (u3)-[:ESCUTA {vezes: 9, ultima_vez: '2024-01-09'}]->(m4)
        CREATE (u3)-[:ESCUTA {vezes: 6, ultima_vez: '2024-01-07'}]->(m8)
        """)
        
        # Relacionamentos de curtida (CURTIU)
        session.run("""
        MATCH (u1:Usuario {id: 123}), (m1:Musica {nome: 'Bohemian Rhapsody'}), (m5:Musica {nome: 'Stairway to Heaven'})
        MATCH (u2:Usuario {id: 124}), (m6:Musica {nome: 'Hotel California'})
        CREATE (u1)-[:CURTIU {data: '2024-01-15'}]->(m1)
        CREATE (u1)-[:CURTIU {data: '2024-01-12'}]->(m5)
        CREATE (u2)-[:CURTIU {data: '2024-01-11'}]->(m6)
        """)
        
        # Relacionamentos de seguir artistas (SEGUE)
        session.run("""
        MATCH (u1:Usuario {id: 123}), (a1:Artista {nome: 'Queen'}), (a3:Artista {nome: 'Led Zeppelin'})
        MATCH (u2:Usuario {id: 124}), (a4:Artista {nome: 'Pink Floyd'}), (a5:Artista {nome: 'Eagles'})
        CREATE (u1)-[:SEGUE {desde: '2024-01-01'}]->(a1)
        CREATE (u1)-[:SEGUE {desde: '2024-01-05'}]->(a3)
        CREATE (u2)-[:SEGUE {desde: '2024-01-03'}]->(a4)
        CREATE (u2)-[:SEGUE {desde: '2024-01-07'}]->(a5)
        """)
        
        print("✅ Grafo completo criado com sucesso!")
        print("Nós: Usuários, Músicas, Artistas, Gêneros")
        print("Arestas: ESCUTA, CURTIU, SEGUE, CANTA, PERTENCE_A")

if __name__ == "__main__":
    criar_grafo_completo()
    driver.close()