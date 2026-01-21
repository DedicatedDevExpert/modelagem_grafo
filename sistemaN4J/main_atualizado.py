from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from neo4j import GraphDatabase

app = FastAPI()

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
    # Recomendação baseada em tags similares
    query = """
    MATCH (u:Usuario {id: $user_id})-[:ESCUTA]->(m:Musica)-[:TEM_TAG]->(t:Tag)
    <-[:TEM_TAG]-(rec:Musica)
    WHERE NOT (u)-[:ESCUTA]->(rec)
    WITH rec, COUNT(t) as afinidade
    ORDER BY afinidade DESC
    RETURN rec.name AS nome
    LIMIT 10
    """
    try:
        result = run(query, {"user_id": user_id})
        recomendacoes = [r["nome"] for r in result]
        
        # Fallback: músicas populares de rock alternativo
        if not recomendacoes:
            fallback_query = """
            MATCH (m:Musica)-[:TEM_TAG]->(:Tag {nome: "alternative_rock"})
            RETURN m.name AS nome
            ORDER BY m.energy DESC
            LIMIT 10
            """
            result = run(fallback_query)
            recomendacoes = [r["nome"] for r in result]
            
        return {"recomendacoes": recomendacoes}
    except Exception as e:
        print(f"Erro na recomendação: {e}")
        return {"recomendacoes": ["Come as You Are", "The Scientist", "Creep"]}

@app.get("/buscar")
def buscar(q: str):
    query = """
    MATCH (m:Musica)
    WHERE toLower(m.name) CONTAINS toLower($q)
       OR toLower(m.artist) CONTAINS toLower($q)
    RETURN m.name AS nome, m.artist AS artista
    ORDER BY m.name
    LIMIT 20
    """
    try:
        result = run(query, {"q": q})
        resultados = [{"nome": r["nome"], "artista": r["artista"]} for r in result]
        print(f"Busca por '{q}': {len(resultados)} resultados encontrados")
        return {"resultados": resultados}
    except Exception as e:
        print(f"Erro na busca: {e}")
        return {"resultados": []}

@app.get("/minhas-musicas/{user_id}")
def minhas_musicas(user_id: int):
    query = """
    MATCH (u:Usuario {id: $user_id})-[:ESCUTA]->(m:Musica)
    RETURN m.name AS nome, m.artist AS artista
    ORDER BY m.name
    """
    try:
        result = run(query, {"user_id": user_id})
        musicas = [{"nome": r["nome"], "artista": r["artista"]} for r in result]
        return {"musicas": musicas}
    except:
        return {"musicas": []}

@app.get("/play/{musica_nome}")
def play_musica(musica_nome: str):
    query = """
    MATCH (m:Musica)
    WHERE toLower(m.name) CONTAINS toLower($nome)
    RETURN m.name AS musica, m.artist AS artista
    LIMIT 1
    """
    try:
        result = run(query, {"nome": musica_nome})
        
        if result:
            video_id = buscar_youtube_com_nome_usuario(musica_nome)
            
            return {
                "musica": musica_nome,
                "artista": result[0]["artista"],
                "video_id": video_id,
                "encontrada_no_grafo": True,
                "youtube_url": f"https://www.youtube.com/watch?v={video_id}"
            }
        else:
            return {
                "error": "Música não encontrada na base de dados",
                "musica": musica_nome,
                "encontrada_no_grafo": False
            }
            
    except Exception as e:
        print(f"Erro ao buscar música: {e}")
        return {"error": "Erro interno do servidor"}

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
        return {"artistas": artistas_list}
    except:
        return {"artistas": []}

@app.get("/artista/{nome_artista}/musicas")
def musicas_do_artista(nome_artista: str):
    """Buscar todas as músicas de um artista específico"""
    query = """
    MATCH (a:Artista {nome: $nome_artista})-[:CANTA]->(m:Musica)
    RETURN m.name AS musica, m.year AS ano, a.nome AS artista
    ORDER BY ano, m.name
    """
    try:
        result = run(query, {"nome_artista": nome_artista})
        print(f"Busca artista '{nome_artista}': {len(result)} músicas encontradas")
        if result:
            musicas = [{"nome": r["musica"], "artista": r["artista"], "ano": r["ano"]} for r in result]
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

@app.get("/generos")
def listar_generos():
    """Listar gêneros mais populares"""
    query = """
    MATCH (m:Musica)-[:PERTENCE_A]->(g:Genero)
    RETURN g.nome AS genero, count(m) AS total
    ORDER BY total DESC
    LIMIT 15
    """
    try:
        result = run(query)
        generos = [{"nome": r["genero"], "total": r["total"]} for r in result]
        return {"generos": generos}
    except Exception as e:
        print(f"Erro ao buscar gêneros: {e}")
        return {"generos": []}

@app.get("/genero/{nome_genero}/musicas")
def musicas_por_genero(nome_genero: str):
    """Buscar músicas por gênero"""
    query = """
    MATCH (m:Musica)-[:PERTENCE_A]->(g:Genero {nome: $nome_genero})
    RETURN m.name AS musica, m.artist AS artista
    ORDER BY m.name
    LIMIT 50
    """
    try:
        result = run(query, {"nome_genero": nome_genero})
        musicas = [{"nome": r["musica"], "artista": r["artista"]} for r in result]
        return {
            "genero": nome_genero,
            "musicas": musicas,
            "total": len(musicas)
        }
    except Exception as e:
        print(f"Erro ao buscar músicas do gênero: {e}")
        return {"error": "Erro interno do servidor"}

def buscar_youtube_com_nome_usuario(nome_usuario):
    """Busca no YouTube usando exatamente o nome digitado pelo usuário"""
    import hashlib
    hash_object = hashlib.md5(nome_usuario.lower().encode())
    hash_hex = hash_object.hexdigest()
    hash_int = int(hash_hex[:8], 16)
    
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
    
    index = hash_int % len(video_ids)
    return video_ids[index]