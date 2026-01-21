from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from neo4j import GraphDatabase
import os
import traceback

app = Flask(__name__)
CORS(app)

# Configuração Neo4j Aura
driver = GraphDatabase.driver("neo4j+s://1ad7b1dc.databases.neo4j.io", auth=("neo4j", "DJyRr34Hd2qs_sVHMPAnRwGbt-HhE1t5sZhNQSwOLA4"))

def execute_query(query, parameters=None):
    """Executa query com tratamento de erro"""
    session = None
    try:
        session = driver.session()
        result = session.run(query, parameters or {})
        return [record for record in result]
    except Exception as e:
        print(f"Erro na query: {e}")
        print(f"Query: {query}")
        print(f"Parameters: {parameters}")
        traceback.print_exc()
        raise e
    finally:
        if session:
            session.close()

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:filename>')
def static_files(filename):
    return send_from_directory('.', filename)

@app.route('/minhas-musicas/<user_id>')
def minhas_musicas(user_id):
    try:
        records = execute_query(
            "MATCH (u:Usuario {nome: $userId})-[r:ESCUTOU]->(m:Musica)-[:CANTADA_POR]->(a:Artista) "
            "RETURN m, a, r ORDER BY r.timestamp DESC",
            {'userId': user_id}
        )
        
        musicas = []
        for record in records:
            musicas.append({
                'id': record['m']['id'],
                'nome': record['m']['nome'],
                'artista': record['a']['nome'],
                'preview_url': record['m'].get('preview_url', ''),
                'timestamp': str(record['r'].get('timestamp', ''))
            })
        
        return jsonify(musicas)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/escutar/<user_id>/<musica_id>', methods=['POST'])
def escutar(user_id, musica_id):
    try:
        execute_query(
            "MATCH (u:Usuario {nome: $userId}), (m:Musica {id: $musicaId}) "
            "MERGE (u)-[r:ESCUTOU]->(m) SET r.timestamp = datetime()",
            {'userId': user_id, 'musicaId': musica_id}
        )
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/buscar')
def buscar():
    try:
        musica = request.args.get('musica', '')
        artista = request.args.get('artista', '')
        
        query = "MATCH (m:Musica)-[:CANTADA_POR]->(a:Artista) WHERE 1=1"
        params = {}
        
        if musica:
            query += " AND toLower(m.nome) CONTAINS toLower($musica)"
            params['musica'] = musica
        if artista:
            query += " AND toLower(a.nome) CONTAINS toLower($artista)"
            params['artista'] = artista
            
        query += " RETURN m, a LIMIT 20"
        
        records = execute_query(query, params)
        musicas = []
        for record in records:
            musicas.append({
                'id': record['m']['id'],
                'nome': record['m']['nome'],
                'artista': record['a']['nome'],
                'preview_url': record['m'].get('preview_url', '')
            })
        
        return jsonify(musicas)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/recomendacoes/<user_id>')
def recomendacoes(user_id):
    try:
        records = execute_query(
            "MATCH (u:Usuario {nome: $userId})-[:ESCUTOU]->(m:Musica)-[:CANTADA_POR]->(a:Artista) "
            "MATCH (a)-[:CANTADA_POR]-(outras:Musica) "
            "WHERE NOT (u)-[:ESCUTOU]->(outras) "
            "RETURN outras, a ORDER BY rand() LIMIT 10",
            {'userId': user_id}
        )
        
        musicas = []
        for record in records:
            musicas.append({
                'id': record['outras']['id'],
                'nome': record['outras']['nome'],
                'artista': record['a']['nome'],
                'preview_url': record['outras'].get('preview_url', '')
            })
        
        return jsonify(musicas)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/artistas')
def artistas():
    try:
        nome = request.args.get('nome', '')
        
        records = execute_query(
            "MATCH (a:Artista) WHERE toLower(a.nome) CONTAINS toLower($nome) RETURN a LIMIT 10",
            {'nome': nome}
        )
        
        artistas_list = []
        for record in records:
            artistas_list.append({
                'nome': record['a']['nome']
            })
        
        return jsonify(artistas_list)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("Servidor rodando em http://localhost:3000")
    app.run(host='0.0.0.0', port=3000, debug=True)