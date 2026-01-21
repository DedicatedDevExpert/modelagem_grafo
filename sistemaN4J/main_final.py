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
    """Sistema de recomendação baseado em conexões no grafo"""
    
    # 1. Recomendação colaborativa: usuários similares
    query_colaborativa = """
    MATCH (u:Usuario {id: $user_id})-[:ESCUTA]->(m:Musica)<-[:ESCUTA]-(outros:Usuario)
    MATCH (outros)-[:ESCUTA]->(recomendada:Musica)
    WHERE NOT (u)-[:ESCUTA]->(recomendada)
    WITH recomendada, COUNT(outros) as similaridade
    ORDER BY similaridade DESC
    RETURN recomendada.name AS nome, recomendada.artist AS artista
    LIMIT 10
    """
    
    try:
        result = run(query_colaborativa, {"user_id": user_id})
        if result:
            recomendacoes = [{"nome": r["nome"], "artista": r["artista"]} for r in result]
            return {"recomendacoes": recomendacoes, "tipo": "Colaborativa"}
    except:
        pass
    
    # 2. Recomendação por tags: músicas com tags similares
    query_tags = """
    MATCH (u:Usuario {id: $user_id})-[:ESCUTA]->(m:Musica)-[:TEM_TAG]->(t:Tag)
    <-[:TEM_TAG]-(rec:Musica)
    WHERE NOT (u)-[:ESCUTA]->(rec)
    WITH rec, COUNT(DISTINCT t) as afinidade
    ORDER BY afinidade DESC
    RETURN rec.name AS nome, rec.artist AS artista
    LIMIT 10
    """
    
    try:
        result = run(query_tags, {"user_id": user_id})
        if result:
            recomendacoes = [{"nome": r["nome"], "artista": r["artista"]} for r in result]
            return {"recomendacoes": recomendacoes, "tipo": "Por Tags"}
    except:
        pass
    
    # 3. Recomendação por gênero: mesmo gênero das músicas escutadas
    query_genero = """
    MATCH (u:Usuario {id: $user_id})-[:ESCUTA]->(m:Musica)-[:PERTENCE_A]->(g:Genero)
    <-[:PERTENCE_A]-(rec:Musica)
    WHERE NOT (u)-[:ESCUTA]->(rec)
    WITH rec, COUNT(DISTINCT g) as relevancia
    ORDER BY relevancia DESC
    RETURN rec.name AS nome, rec.artist AS artista
    LIMIT 10
    """
    
    try:
        result = run(query_genero, {"user_id": user_id})
        if result:
            recomendacoes = [{"nome": r["nome"], "artista": r["artista"]} for r in result]
            return {"recomendacoes": recomendacoes, "tipo": "Por Gênero"}
    except:
        pass
    
    # 4. Fallback: músicas populares por energia
    query_populares = """
    MATCH (m:Musica)-[:TEM_TAG]->(:Tag {nome: "rock"})
    WHERE m.energy > 0.7
    RETURN m.name AS nome, m.artist AS artista
    ORDER BY m.energy DESC
    LIMIT 10
    """
    
    try:
        result = run(query_populares)
        recomendacoes = [{"nome": r["nome"], "artista": r["artista"]} for r in result]
        return {"recomendacoes": recomendacoes, "tipo": "Populares"}
    except:
        return {"recomendacoes": [], "tipo": "Erro"}

@app.get("/buscar")
def buscar(q: str):
    """Busca universal: músicas e artistas"""
    query = """
    MATCH (m:Musica)
    WHERE toLower(m.name) CONTAINS toLower($q)
       OR toLower(m.artist) CONTAINS toLower($q)
    RETURN m.name AS nome, m.artist AS artista
    ORDER BY m.name
    LIMIT 50
    """
    try:
        result = run(query, {"q": q})
        resultados = [{"nome": r["nome"], "artista": r["artista"]} for r in result]
        return {"resultados": resultados}
    except Exception as e:
        print(f"Erro na busca: {e}")
        return {"resultados": []}

@app.get("/minhas-musicas/{user_id}")
def minhas_musicas(user_id: int):
    """Histórico de escuta do usuário"""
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
    """Verificar se música existe no grafo"""
    query = """
    MATCH (m:Musica)
    WHERE toLower(m.name) CONTAINS toLower($nome)
    RETURN m.name AS musica, m.artist AS artista
    LIMIT 1
    """
    try:
        result = run(query, {"nome": musica_nome})
        
        if result:
            video_id = gerar_video_id(musica_nome)
            return {
                "musica": musica_nome,
                "artista": result[0]["artista"],
                "video_id": video_id,
                "encontrada_no_grafo": True
            }
        else:
            return {
                "error": "Música não encontrada na base de dados",
                "musica": musica_nome,
                "encontrada_no_grafo": False
            }
    except Exception as e:
        return {"error": "Erro interno do servidor"}

@app.get("/artista/{nome_artista}/musicas")
def musicas_do_artista(nome_artista: str):
    """Músicas de um artista específico"""
    query = """
    MATCH (a:Artista {nome: $nome_artista})-[:CANTA]->(m:Musica)
    RETURN m.name AS musica, m.artist AS artista, m.year AS ano
    ORDER BY m.year, m.name
    LIMIT 100
    """
    try:
        result = run(query, {"nome_artista": nome_artista})
        if result:
            musicas = [{"nome": r["musica"], "artista": r["artista"]} for r in result]
            return {"artista": nome_artista, "musicas": musicas, "total": len(musicas)}
        else:
            return {"error": f"Artista '{nome_artista}' não encontrado"}
    except Exception as e:
        return {"error": "Erro interno do servidor"}

@app.get("/curtir/{user_id}/{musica_nome}")
def curtir_musica(user_id: int, musica_nome: str):
    """Adicionar interação CURTIU no grafo"""
    query = """
    MATCH (u:Usuario {id: $user_id}), (m:Musica {name: $musica_nome})
    MERGE (u)-[:CURTIU {data: datetime()}]->(m)
    RETURN "Música curtida" AS resultado
    """
    try:
        run(query, {"user_id": user_id, "musica_nome": musica_nome})
        return {"status": "Música curtida com sucesso"}
    except:
        return {"error": "Erro ao curtir música"}

@app.get("/seguir/{user_id}/{nome_artista}")
def seguir_artista(user_id: int, nome_artista: str):
    """Adicionar interação SEGUE no grafo"""
    query = """
    MATCH (u:Usuario {id: $user_id}), (a:Artista {nome: $nome_artista})
    MERGE (u)-[:SEGUE {desde: datetime()}]->(a)
    RETURN "Artista seguido" AS resultado
    """
    try:
        run(query, {"user_id": user_id, "nome_artista": nome_artista})
        return {"status": "Artista seguido com sucesso"}
    except:
        return {"error": "Erro ao seguir artista"}

@app.get("/escutar/{user_id}/{musica_nome}")
def escutar_musica(user_id: int, musica_nome: str):
    """Registrar escuta no grafo"""
    query = """
    MATCH (u:Usuario {id: $user_id}), (m:Musica {name: $musica_nome})
    MERGE (u)-[e:ESCUTA]->(m)
    ON CREATE SET e.vezes = 1, e.primeira_vez = datetime()
    ON MATCH SET e.vezes = e.vezes + 1, e.ultima_vez = datetime()
    RETURN e.vezes AS total_escutas
    """
    try:
        result = run(query, {"user_id": user_id, "musica_nome": musica_nome})
        return {"status": "Escuta registrada", "total": result[0]["total_escutas"] if result else 1}
    except:
        return {"error": "Erro ao registrar escuta"}

def gerar_video_id(nome_musica):
    """Gerar video_id consistente para YouTube"""
    import hashlib
    hash_object = hashlib.md5(nome_musica.lower().encode())
    hash_hex = hash_object.hexdigest()
    hash_int = int(hash_hex[:8], 16)
    
    video_ids = [
        "fJ9rUzIMcZQ", "YkgkThdzX-8", "09839DpTctU", "QkF3oxziUI4",
        "-tJYN-eG1zk", "A_MjCqQoLLA", "IXdNnw99-Ic", "YR5ApYxkU-U",
        "jfKfPfyJRdk", "dQw4w9WgXcQ", "hTWKbfoikeg", "kJQP7kiw5Fk"
    ]
    
    return video_ids[hash_int % len(video_ids)]