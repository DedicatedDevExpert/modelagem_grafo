from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from neo4j import GraphDatabase

app = FastAPI()

# Servir arquivos estáticos
app.mount("/static", StaticFiles(directory="."), name="static")

@app.get("/")
def read_index():
    return FileResponse('index.html')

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

@app.get("/debug-busca/{termo}")
def debug_busca(termo: str):
    """Debug específico para buscas"""
    try:
        # Teste 1: Busca exata
        query1 = "MATCH (m:Musica) WHERE m.name = $termo RETURN m.name, m.artist LIMIT 5"
        result1 = run(query1, {"termo": termo})
        
        # Teste 2: Busca case insensitive
        query2 = "MATCH (m:Musica) WHERE toLower(m.name) = toLower($termo) RETURN m.name, m.artist LIMIT 5"
        result2 = run(query2, {"termo": termo})
        
        # Teste 3: Busca com CONTAINS
        query3 = "MATCH (m:Musica) WHERE toLower(m.name) CONTAINS toLower($termo) RETURN m.name, m.artist LIMIT 5"
        result3 = run(query3, {"termo": termo})
        
        # Teste 4: Busca parcial
        query4 = "MATCH (m:Musica) WHERE toLower(m.name) CONTAINS $termo RETURN m.name, m.artist LIMIT 5"
        result4 = run(query4, {"termo": termo.lower()})
        
        return {
            "termo_buscado": termo,
            "busca_exata": [dict(r) for r in result1],
            "busca_case_insensitive": [dict(r) for r in result2], 
            "busca_contains": [dict(r) for r in result3],
            "busca_parcial": [dict(r) for r in result4]
        }
    except Exception as e:
        return {"erro": str(e)}

@app.get("/health")
def health():
    r = run("RETURN 'NeoMusic Online' AS msg")
    return {"status": r[0]["msg"]}

@app.get("/buscar")
def buscar(q: str, artista: str = None):
    try:
        if artista:
            query = """
            MATCH (m:Musica)
            WHERE toLower(m.name) CONTAINS toLower($q)
            AND toLower(m.artist) CONTAINS toLower($artista)
            RETURN m.name AS nome, 
                   m.artist AS artista,
                   m.spotify_preview_url AS preview_url
            LIMIT 20
            """
            result = run(query, {"q": q, "artista": artista})
            resultados = [{"nome": r["nome"], "artista": r["artista"], "preview_url": r["preview_url"]} for r in result]
            print(f"Busca refinada por '{q}' do artista '{artista}': {len(resultados)} resultados")
        else:
            query = """
            MATCH (m:Musica)
            WHERE toLower(m.name) CONTAINS toLower($q)
            RETURN m.name AS nome,
                   m.artist AS artista,
                   m.spotify_preview_url AS preview_url
            LIMIT 20
            """
            result = run(query, {"q": q})
            resultados = [{"nome": r["nome"], "artista": r["artista"], "preview_url": r["preview_url"]} for r in result]
            print(f"Busca por '{q}': {len(resultados)} resultados encontrados")
        
        return {"resultados": resultados}
    except Exception as e:
        print(f"Erro na busca: {e}")
        return {"resultados": []}

@app.get("/play/{musica_nome}")
def play_musica(musica_nome: str, artista: str = None):
    try:
        if artista:
            query = """
            MATCH (m:Musica)
            WHERE toLower(m.name) CONTAINS toLower($nome)
            AND toLower(m.artist) CONTAINS toLower($artista)
            RETURN m.name AS musica, 
                   m.artist AS artista,
                   m.spotify_preview_url AS preview_url
            LIMIT 1
            """
            params = {"nome": musica_nome, "artista": artista}
        else:
            query = """
            MATCH (m:Musica)
            WHERE toLower(m.name) CONTAINS toLower($nome)
            RETURN m.name AS musica, 
                   m.artist AS artista,
                   m.spotify_preview_url AS preview_url
            LIMIT 1
            """
            params = {"nome": musica_nome}
        
        result = run(query, params)
        
        if result:
            return {
                "musica": result[0]["musica"],
                "artista": result[0]["artista"],
                "preview_url": result[0]["preview_url"],
                "encontrada_no_grafo": True
            }
        else:
            return {
                "error": f"Música '{musica_nome}' não encontrada",
                "musica": musica_nome,
                "encontrada_no_grafo": False
            }
            
    except Exception as e:
        print(f"Erro ao buscar música: {e}")
        return {"error": "Erro interno do servidor"}

@app.get("/recomendar/{user_id}")
def recomendar(user_id: int):
    # Recomendação colaborativa baseada em usuários similares
    query = """
    MATCH (u:Usuario {id: $user_id})-[:CURTIU]->(m:Musica)<-[:CURTIU]-(outro:Usuario)
    WHERE outro <> u
    MATCH (outro)-[:CURTIU]->(rec:Musica)
    WHERE NOT (u)-[:CURTIU]->(rec)
    RETURN rec.name AS musica,
           rec.artist AS artista,
           rec.spotify_preview_url AS preview_url,
           count(*) AS relevancia
    ORDER BY relevancia DESC
    LIMIT 10
    """
    try:
        result = run(query, {"user_id": user_id})
        if result:
            recomendacoes = [{
                "nome": r["musica"], 
                "artista": r["artista"],
                "preview_url": r["preview_url"],
                "relevancia": r["relevancia"]
            } for r in result]
            return {"recomendacoes": recomendacoes}
        else:
            # Fallback: músicas populares se não há dados colaborativos
            fallback_query = """
            MATCH (m:Musica)
            WHERE m.spotify_preview_url IS NOT NULL
            RETURN m.name AS musica,
                   m.artist AS artista, 
                   m.spotify_preview_url AS preview_url
            LIMIT 10
            """
            fallback_result = run(fallback_query)
            recomendacoes = [{
                "nome": r["musica"],
                "artista": r["artista"], 
                "preview_url": r["preview_url"],
                "relevancia": 1
            } for r in fallback_result]
            return {"recomendacoes": recomendacoes}
            
    except Exception as e:
        print(f"Erro na recomendação: {e}")
        return {"recomendacoes": []}

@app.get("/recomendar-artistas/{user_id}")
def recomendar_artistas(user_id: int):
    # Recomendação de artistas baseada em colaboração
    query = """
    MATCH (u:Usuario {id: $user_id})-[:CURTIU]->(:Musica)<-[:CURTIU]-(outro:Usuario)
    WHERE outro <> u
    MATCH (outro)-[:CURTIU]->(:Musica)<-[:CANTA]-(a:Artista)
    WHERE NOT EXISTS {
        MATCH (u)-[:CURTIU]->(:Musica)<-[:CANTA]-(a)
    }
    RETURN a.nome AS artista,
           count(*) AS relevancia
    ORDER BY relevancia DESC
    LIMIT 10
    """
    try:
        result = run(query, {"user_id": user_id})
        artistas = [{"nome": r["artista"], "relevancia": r["relevancia"]} for r in result]
        return {"artistas": artistas}
    except Exception as e:
        print(f"Erro na recomendação de artistas: {e}")
        return {"artistas": []}

@app.post("/curtir/{user_id}/{musica_nome}")
def curtir_musica(user_id: int, musica_nome: str, artista: str = None):
    """Adicionar curtida para alimentar sistema de recomendação"""
    if artista:
        query = """
        MATCH (u:Usuario {id: $user_id}), (m:Musica)
        WHERE toLower(m.name) CONTAINS toLower($musica_nome)
        AND toLower(m.artist) CONTAINS toLower($artista)
        MERGE (u)-[:CURTIU]->(m)
        RETURN m.name AS musica
        """
        params = {"user_id": user_id, "musica_nome": musica_nome, "artista": artista}
    else:
        query = """
        MATCH (u:Usuario {id: $user_id}), (m:Musica)
        WHERE toLower(m.name) CONTAINS toLower($musica_nome)
        MERGE (u)-[:CURTIU]->(m)
        RETURN m.name AS musica
        """
        params = {"user_id": user_id, "musica_nome": musica_nome}
    
    try:
        result = run(query, params)
        if result:
            return {"success": True, "musica": result[0]["musica"]}
        return {"success": False}
    except Exception as e:
        print(f"Erro ao curtir música: {e}")
        return {"success": False}

@app.get("/minhas-musicas/{user_id}")
def minhas_musicas(user_id: int):
    # Query usando relacionamento [:ESCUTOU] para buscar histórico
    query = """
    MATCH (u:Usuario {id: $user_id})-[e:ESCUTOU]->(m:Musica)
    RETURN m.name AS nome,
           m.artist AS artista,
           m.spotify_preview_url AS preview_url,
           e.vezes AS vezes,
           e.timestamp AS timestamp
    ORDER BY e.timestamp DESC
    LIMIT 50
    """
    try:
        result = run(query, {"user_id": user_id})
        if result:
            musicas = [{
                "nome": r["nome"],
                "artista": r["artista"], 
                "preview_url": r["preview_url"],
                "vezes": r["vezes"],
                "timestamp": r["timestamp"]
            } for r in result]
            return {"musicas": musicas}
        else:
            return {"musicas": []}
    except Exception as e:
        print(f"Erro em minhas músicas: {e}")
        return {"musicas": []}

@app.post("/adicionar-historico/{user_id}/{musica_nome}")
def adicionar_historico(user_id: int, musica_nome: str, artista: str = None):
    if artista:
        query = """
        MATCH (u:Usuario {id: $user_id}), (m:Musica)
        WHERE toLower(m.name) CONTAINS toLower($musica_nome)
        AND toLower(m.artist) CONTAINS toLower($artista)
        MERGE (u)-[:ESCUTA]->(m)
        RETURN m.name AS musica
        """
        params = {"user_id": user_id, "musica_nome": musica_nome, "artista": artista}
    else:
        query = """
        MATCH (u:Usuario {id: $user_id}), (m:Musica)
        WHERE toLower(m.name) CONTAINS toLower($musica_nome)
        MERGE (u)-[:ESCUTA]->(m)
        RETURN m.name AS musica
        """
        params = {"user_id": user_id, "musica_nome": musica_nome}
    
    try:
        result = run(query, params)
        if result:
            return {"success": True, "musica": result[0]["musica"]}
        return {"success": False}
    except Exception as e:
        print(f"Erro ao adicionar ao histórico: {e}")
        return {"success": False}

@app.get("/artistas")
def artistas(q: str):
    query = """
    MATCH (a:Artista)
    WHERE toLower(COALESCE(a.name, a.nome, a.artist)) CONTAINS toLower($q)
    RETURN COALESCE(a.name, a.nome, a.artist) AS nome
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
    query = """
    MATCH (m:Musica)
    WHERE toLower(m.artist) CONTAINS toLower($nome_artista)
    RETURN m.name AS musica, 
           m.artist AS artista,
           m.spotify_preview_url AS preview_url
    ORDER BY musica
    LIMIT 50
    """
    try:
        result = run(query, {"nome_artista": nome_artista})
        print(f"Busca artista '{nome_artista}': {len(result)} músicas encontradas")
        if result:
            musicas = [{"nome": r["musica"], "artista": r["artista"], "preview_url": r["preview_url"]} for r in result]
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