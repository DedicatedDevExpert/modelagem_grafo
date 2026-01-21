// CONSULTAS NEO4J REFINADAS PARA BUSCA POR ARTISTA E MÚSICA
// Estas consultas devem ser implementadas no backend da API

// 1. BUSCA REFINADA - MÚSICA E ARTISTA JUNTOS (RECOMENDADA)
// Garante que tanto o nome da música quanto o artista sejam verificados
MATCH (m:Musica)-[:CANTA]->(a:Artista)
WHERE toLower(m.name) = toLower($nome_musica) 
  AND toLower(a.nome) = toLower($nome_artista)
RETURN m.name AS musica, 
       a.nome AS artista, 
       m.spotify_id AS spotify_id,
       m.genero AS genero
LIMIT 1;

// 2. BUSCA FLEXÍVEL - MÚSICA E ARTISTA COM TOLERÂNCIA
// Permite correspondência parcial para melhorar a taxa de sucesso
MATCH (m:Musica)-[:CANTA]->(a:Artista)
WHERE toLower(m.name) CONTAINS toLower($nome_musica) 
  AND toLower(a.nome) CONTAINS toLower($nome_artista)
RETURN m.name AS musica, 
       a.nome AS artista, 
       m.spotify_id AS spotify_id,
       m.genero AS genero
ORDER BY 
  CASE WHEN toLower(m.name) = toLower($nome_musica) THEN 1 ELSE 2 END,
  CASE WHEN toLower(a.nome) = toLower($nome_artista) THEN 1 ELSE 2 END
LIMIT 5;

// 3. BUSCA APENAS POR MÚSICA (FALLBACK)
// Usar quando o artista não for fornecido
MATCH (m:Musica)-[:CANTA]->(a:Artista)
WHERE toLower(m.name) CONTAINS toLower($nome_musica)
RETURN m.name AS musica, 
       a.nome AS artista, 
       m.spotify_id AS spotify_id,
       m.genero AS genero
ORDER BY 
  CASE WHEN toLower(m.name) = toLower($nome_musica) THEN 1 ELSE 2 END
LIMIT 10;

// 4. VERIFICAÇÃO DE EXISTÊNCIA ANTES DE TOCAR
// Consulta para verificar se a música existe antes de tentar reproduzir
MATCH (m:Musica)-[:CANTA]->(a:Artista)
WHERE toLower(m.name) = toLower($nome_musica) 
  AND (
    $nome_artista IS NULL 
    OR toLower(a.nome) = toLower($nome_artista)
    OR toLower(a.nome) CONTAINS toLower($nome_artista)
  )
RETURN m.name AS musica, 
       a.nome AS artista, 
       m.spotify_id AS spotify_id,
       COUNT(*) AS total_encontradas
LIMIT 1;

// 5. BUSCA POR ARTISTA COM TODAS AS MÚSICAS
// Para a função buscarArtista()
MATCH (a:Artista)<-[:CANTA]-(m:Musica)
WHERE toLower(a.nome) CONTAINS toLower($nome_artista)
RETURN a.nome AS artista,
       COLLECT({
         nome: m.name,
         artista: a.nome,
         spotify_id: m.spotify_id,
         genero: m.genero
       }) AS musicas,
       COUNT(m) AS total
ORDER BY total DESC
LIMIT 1;

// 6. RECOMENDAÇÕES BASEADAS EM HISTÓRICO DO USUÁRIO
// Melhorar as recomendações considerando artistas similares
MATCH (u:Usuario {id: $user_id})-[:ESCUTOU]->(m1:Musica)-[:CANTA]->(a1:Artista)
MATCH (a1)-[:SIMILAR_TO]-(a2:Artista)<-[:CANTA]-(m2:Musica)
WHERE NOT (u)-[:ESCUTOU]->(m2)
RETURN m2.name AS musica,
       a2.nome AS artista,
       m2.spotify_id AS spotify_id,
       COUNT(*) AS relevancia
ORDER BY relevancia DESC
LIMIT 10;

// EXEMPLO DE IMPLEMENTAÇÃO NO BACKEND (Python/FastAPI)
/*
from neo4j import GraphDatabase

class MusicService:
    def __init__(self, uri, user, password):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
    
    def buscar_musica_refinada(self, nome_musica, nome_artista=None):
        with self.driver.session() as session:
            if nome_artista:
                # Busca refinada com artista
                result = session.run("""
                    MATCH (m:Musica)-[:CANTA]->(a:Artista)
                    WHERE toLower(m.name) = toLower($nome_musica) 
                      AND toLower(a.nome) = toLower($nome_artista)
                    RETURN m.name AS musica, 
                           a.nome AS artista, 
                           m.spotify_id AS spotify_id
                    LIMIT 1
                """, nome_musica=nome_musica, nome_artista=nome_artista)
                
                record = result.single()
                if record:
                    return {
                        "encontrada_no_grafo": True,
                        "musica": record["musica"],
                        "artista": record["artista"],
                        "spotify_id": record["spotify_id"]
                    }
                
                # Fallback: busca flexível
                result = session.run("""
                    MATCH (m:Musica)-[:CANTA]->(a:Artista)
                    WHERE toLower(m.name) CONTAINS toLower($nome_musica) 
                      AND toLower(a.nome) CONTAINS toLower($nome_artista)
                    RETURN m.name AS musica, 
                           a.nome AS artista, 
                           m.spotify_id AS spotify_id
                    ORDER BY 
                      CASE WHEN toLower(m.name) = toLower($nome_musica) THEN 1 ELSE 2 END
                    LIMIT 1
                """, nome_musica=nome_musica, nome_artista=nome_artista)
                
                record = result.single()
                if record:
                    return {
                        "encontrada_no_grafo": True,
                        "musica": record["musica"],
                        "artista": record["artista"],
                        "spotify_id": record["spotify_id"],
                        "correspondencia_parcial": True
                    }
            
            else:
                # Busca apenas por música
                result = session.run("""
                    MATCH (m:Musica)-[:CANTA]->(a:Artista)
                    WHERE toLower(m.name) CONTAINS toLower($nome_musica)
                    RETURN m.name AS musica, 
                           a.nome AS artista, 
                           m.spotify_id AS spotify_id
                    ORDER BY 
                      CASE WHEN toLower(m.name) = toLower($nome_musica) THEN 1 ELSE 2 END
                    LIMIT 1
                """, nome_musica=nome_musica)
                
                record = result.single()
                if record:
                    return {
                        "encontrada_no_grafo": True,
                        "musica": record["musica"],
                        "artista": record["artista"],
                        "spotify_id": record["spotify_id"]
                    }
            
            return {"error": "Música não encontrada na base de dados"}
*/

// ENDPOINTS DA API RECOMENDADOS:

// GET /play/{nome_musica}?artista={nome_artista}
// - Busca refinada por música e artista
// - Retorna dados da música se encontrada no grafo
// - Inclui spotify_id para melhor correspondência no YouTube

// GET /buscar?q={nome_musica}&artista={nome_artista}
// - Busca geral com filtro por artista
// - Retorna lista de resultados ordenados por relevância

// GET /artista/{nome_artista}/musicas
// - Lista todas as músicas de um artista específico
// - Inclui informações completas de cada música

// MELHORIAS IMPLEMENTADAS:
// ✅ Busca refinada com artista e música
// ✅ Correspondência case-insensitive
// ✅ Busca flexível com tolerância
// ✅ Verificação de correspondência antes de tocar
// ✅ Feedback visual sobre qualidade da correspondência
// ✅ Múltiplas estratégias de busca no YouTube
// ✅ Score de confiabilidade para resultados