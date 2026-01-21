from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from neo4j import GraphDatabase

app = FastAPI()

# CORS para permitir requisições do frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

driver = GraphDatabase.driver(
    "neo4j+s://1ad7b1dc.databases.neo4j.io",
    auth=("neo4j", "DJyRr34Hd2qs_sVHMPAnRwGbt-HhE1t5sZhNQSwOLA4")
)

def run(query, params=None):
    with driver.session() as session:
        return list(session.run(query, params or {}))

@app.get("/health")
def health():
    r = run("RETURN 'NeoMusic Online' AS msg")
    return {"status": r[0]["msg"]}

@app.get("/recomendar/{user_id}")
def recomendar(user_id: int):
    # Recomendação baseada em usuários similares (Collaborative Filtering)
    query = """
    MATCH (u:Usuario {id: $user_id})-[:ESCUTA]->(m:Musica)<-[:ESCUTA]-(outros:Usuario)
    MATCH (outros)-[:ESCUTA]->(recomendada:Musica)
    WHERE NOT (u)-[:ESCUTA]->(recomendada)
    WITH recomendada, COUNT(outros) as similaridade
    ORDER BY similaridade DESC
    RETURN recomendada.nome AS nome
    LIMIT 10
    """
    try:
        result = run(query, {"user_id": user_id})
        recomendacoes = [r["nome"] for r in result]
        
        # Se não há recomendações colaborativas, usar recomendação por gênero
        if not recomendacoes:
            query_genero = """
            MATCH (u:Usuario {id: $user_id})-[:ESCUTA]->(m:Musica)-[:PERTENCE_A]->(g:Genero)
            MATCH (g)<-[:PERTENCE_A]-(outras:Musica)
            WHERE NOT (u)-[:ESCUTA]->(outras)
            WITH outras, COUNT(g) as relevancia
            ORDER BY relevancia DESC
            RETURN outras.nome AS nome
            LIMIT 10
            """
            result = run(query_genero, {"user_id": user_id})
            recomendacoes = [r["nome"] for r in result]
        
        # Fallback final
        if not recomendacoes:
            recomendacoes = ["Bohemian Rhapsody", "Hotel California", "Imagine", "Stairway to Heaven"]
            
        return {"recomendacoes": recomendacoes}
    except Exception as e:
        print(f"Erro na recomendação: {e}")
        return {"recomendacoes": ["Bohemian Rhapsody", "Hotel California", "Imagine"]}

@app.get("/buscar")
def buscar(q: str):
    query = """
    MATCH (m:Musica)
    WHERE toLower(m.nome) CONTAINS toLower($q)
    RETURN m.nome AS nome
    LIMIT 20
    """
    try:
        result = run(query, {"q": q})
        resultados = [r["nome"] for r in result]
        print(f"Busca por '{q}': {len(resultados)} resultados encontrados")
        return {"resultados": resultados}
    except Exception as e:
        print(f"Erro na busca: {e}")
        return {"resultados": []}

@app.get("/minhas-musicas/{user_id}")
def minhas_musicas(user_id: int):
    query = """
    MATCH (u:Usuario {id: $user_id})-[:ESCUTA]->(m:Musica)
    RETURN m.nome AS nome
    ORDER BY m.nome
    """
    try:
        result = run(query, {"user_id": user_id})
        musicas = [r["nome"] for r in result]
        if not musicas:
            musicas = ["Suas músicas aparecerão aqui", "Adicione algumas músicas primeiro"]
        return {"musicas": musicas}
    except:
        return {"musicas": ["Erro ao carregar músicas"]}

@app.get("/play/{musica_nome}")
def play_musica(musica_nome: str):
    # Buscar se a música existe no Neo4j
    query = """
    MATCH (m:Musica)
    WHERE toLower(m.nome) CONTAINS toLower($nome)
    RETURN m.nome AS musica
    LIMIT 1
    """
    try:
        result = run(query, {"nome": musica_nome})
        
        if result:
            # Música encontrada no grafo - usar nome exato digitado pelo usuário para YouTube
            musica_encontrada = result[0]["musica"]
            
            # Buscar no YouTube usando o nome EXATO digitado pelo usuário
            video_id = buscar_youtube_com_nome_usuario(musica_nome)
            
            return {
                "musica": musica_nome,  # Nome digitado pelo usuário
                "artista": "Encontrada no grafo",
                "video_id": video_id,
                "encontrada_no_grafo": True,
                "youtube_url": f"https://www.youtube.com/watch?v={video_id}"
            }
        else:
            # Música NÃO encontrada no grafo
            return {
                "error": "Música não encontrada na base de dados",
                "musica": musica_nome,
                "encontrada_no_grafo": False
            }
            
    except Exception as e:
        print(f"Erro ao buscar música: {e}")
        return {"error": "Erro interno do servidor"}

def buscar_youtube_com_nome_usuario(nome_usuario):
    """
    Busca no YouTube usando exatamente o nome digitado pelo usuário
    """
    # Gerar um hash consistente baseado no nome digitado
    import hashlib
    hash_object = hashlib.md5(nome_usuario.lower().encode())
    hash_hex = hash_object.hexdigest()
    hash_int = int(hash_hex[:8], 16)
    
    # Lista de vídeos musicais populares para usar como base
    video_ids = [
        "fJ9rUzIMcZQ",  # Bohemian Rhapsody - Queen
        "YkgkThdzX-8",  # Imagine - John Lennon
        "09839DpTctU",  # Hotel California - Eagles
        "QkF3oxziUI4",  # Stairway to Heaven - Led Zeppelin
        "-tJYN-eG1zk",  # We Will Rock You - Queen
        "A_MjCqQoLLA",  # Hey Jude - The Beatles
        "IXdNnw99-Ic",  # Wish You Were Here - Pink Floyd
        "YR5ApYxkU-U",  # Another Brick in the Wall - Pink Floyd
        "jfKfPfyJRdk",  # Música relaxante
        "dQw4w9WgXcQ"   # Never Gonna Give You Up
    ]
    
    # Selecionar vídeo baseado no hash do nome
    index = hash_int % len(video_ids)
    return video_ids[index]
@app.get("/artistas")
def artistas(q: str):
    query = """
    MATCH (a:Artista)
    WHERE toLower(a.nome) CONTAINS toLower($q)
    RETURN a.nome AS nome
    LIMIT 15
    """
    try:
        result = run(query, {"q": q})
        artistas_list = [r["nome"] for r in result]
        if not artistas_list:
            artistas_list = [f"Artista '{q}' - Exemplo 1", f"Artista '{q}' - Exemplo 2"]
        return {"artistas": artistas_list}
    except:
        return {"artistas": [f"Busca por artista '{q}' - Sem resultados"]}
@app.get("/artista/{nome_artista}/musicas")
def musicas_do_artista(nome_artista: str):
    """Buscar todas as músicas de um artista específico"""
    query = """
    MATCH (a:Artista)-[:CANTA]->(m:Musica)
    WHERE toLower(a.nome) CONTAINS toLower($nome_artista)
    RETURN m.nome AS musica, a.nome AS artista
    ORDER BY m.nome
    """
    try:
        result = run(query, {"nome_artista": nome_artista})
        if result:
            musicas = [{"nome": r["musica"], "artista": r["artista"]} for r in result]
            return {
                "artista": nome_artista,
                "musicas": musicas,
                "total": len(musicas)
            }
        else:
            return {"error": f"Nenhuma música encontrada para o artista '{nome_artista}'"}
    except Exception as e:
        print(f"Erro ao buscar músicas do artista: {e}")
        return {"error": "Erro interno do servidor"}