from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from neo4j import GraphDatabase

app = Flask(__name__)
CORS(app)

# Conexão Neo4j Aura
driver = GraphDatabase.driver("neo4j+s://1ad7b1dc.databases.neo4j.io", auth=("neo4j", "DJyRr34Hd2qs_sVHMPAnRwGbt-HhE1t5sZhNQSwOLA4"))

@app.route('/health')
def health():
    return jsonify({'status': 'OK', 'message': 'API funcionando'})

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/app.js')
def app_js():
    return send_from_directory('.', 'app.js')

@app.route('/<path:filename>')
def static_files(filename):
    return send_from_directory('.', filename)

@app.route('/minhas-musicas/<user_id>')
def minhas_musicas(user_id):
    print(f"=== ENDPOINT /minhas-musicas/{user_id} ===")
    session = driver.session()
    try:
        print(f"Executando query para usuário: {user_id}")
        
        # Debug: verificar se usuário existe
        user_check = session.run(
            "MATCH (u:Usuario {nome: $userId}) RETURN u",
            userId=user_id
        ).single()
        
        if not user_check:
            print(f"Usuário '{user_id}' não encontrado no banco")
            # Mostrar usuários existentes
            users = session.run("MATCH (u:Usuario) RETURN u.nome LIMIT 5").data()
            print(f"Usuários existentes: {[u['u.nome'] for u in users]}")
            return jsonify([])
        
        print(f"Usuário encontrado: {user_check['u']['nome']}")
        
        # Buscar relacionamentos ESCUTOU
        result = session.run(
            "MATCH (u:Usuario {nome: $userId})-[r:ESCUTOU]->(m:Musica) "
            "RETURN m, r.vezes as vezes, r.timestamp as timestamp "
            "ORDER BY r.timestamp DESC LIMIT 20",
            userId=user_id
        )
        
        musicas = []
        for record in result:
            m = record['m']
            vezes = record.get('vezes', 1)
            timestamp = record.get('timestamp')
            
            musicas.append({
                'id': m.get('track_id', str(m.id)),
                'nome': m.get('name', 'Música sem nome'),
                'artista': m.get('artist', 'Artista desconhecido'),
                'preview_url': m.get('spotify_preview_url', ''),
                'vezes': vezes,
                'timestamp': str(timestamp) if timestamp else None
            })
        
        print(f"Encontradas {len(musicas)} músicas no histórico")
        if len(musicas) > 0:
            print(f"Primeira música: {musicas[0]['nome']} - {musicas[0]['artista']} (escutada {musicas[0]['vezes']} vezes)")
        
        return jsonify(musicas)
    except Exception as e:
        print(f"Erro em minhas_musicas: {e}")
        return jsonify([])
    finally:
        session.close()

@app.route('/recomendacoes/<user_id>')
def recomendacoes(user_id):
    session = driver.session()
    try:
        print(f"=== ENDPOINT /recomendacoes/{user_id} ===")
        # Query simplificada - pegar músicas aleatórias como recomendações
        result = session.run(
            "MATCH (m:Musica) WHERE m.name IS NOT NULL "
            "RETURN m ORDER BY rand() LIMIT 12"
        )
        
        musicas = []
        for record in result:
            m = record['m']
            musicas.append({
                'id': m.get('track_id', str(m.id)),
                'nome': m.get('name', 'Música sem nome'),
                'artista': m.get('artist', 'Artista desconhecido'),
                'preview_url': m.get('spotify_preview_url', '')
            })
        
        print(f"Recomendações encontradas: {len(musicas)}")
        return jsonify(musicas)
    except Exception as e:
        print(f"Erro em recomendacoes: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@app.route('/buscar')
def buscar():
    session = driver.session()
    try:
        musica = request.args.get('musica', '')
        artista = request.args.get('artista', '')
        
        print(f"=== BUSCAR: musica='{musica}', artista='{artista}' ===")
        
        # Query simplificada sem dependência de relacionamentos
        query = "MATCH (m:Musica) WHERE m.name IS NOT NULL"
        params = {}
        
        if musica:
            query += " AND toLower(m.name) CONTAINS toLower($musica)"
            params['musica'] = musica
        if artista:
            query += " AND toLower(m.artist) CONTAINS toLower($artista)"
            params['artista'] = artista
            
        query += " RETURN m LIMIT 20"
        
        result = session.run(query, params)
        musicas = []
        for record in result:
            m = record['m']
            musicas.append({
                'id': m.get('track_id', str(m.id)),
                'nome': m.get('name', 'Música sem nome'),
                'artista': m.get('artist', 'Artista desconhecido'),
                'preview_url': m.get('spotify_preview_url', '')
            })
        
        print(f"Busca encontrou {len(musicas)} músicas")
        return jsonify(musicas)
    except Exception as e:
        print(f"Erro em buscar: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@app.route('/escutar/<user_id>/<musica_nome>', methods=['POST'])
def escutar(user_id, musica_nome):
    session = driver.session()
    try:
        print(f"=== ENDPOINT /escutar/{user_id}/{musica_nome} ===")
        artista = request.args.get('artista', '')
        
        # Debug: verificar se usuário existe
        user_check = session.run(
            "MATCH (u:Usuario {nome: $userId}) RETURN u",
            userId=user_id
        ).single()
        
        if not user_check:
            print(f"Criando usuário: {user_id}")
            session.run(
                "CREATE (u:Usuario {nome: $userId})",
                userId=user_id
            )
        else:
            print(f"Usuário {user_id} já existe")
        
        # Encontrar a música pelo nome (busca mais flexível)
        if artista:
            result = session.run(
                "MATCH (m:Musica) WHERE toLower(m.name) CONTAINS toLower($musica) "
                "AND toLower(m.artist) CONTAINS toLower($artista) "
                "RETURN m LIMIT 1",
                musica=musica_nome, artista=artista
            )
        else:
            result = session.run(
                "MATCH (m:Musica) WHERE toLower(m.name) CONTAINS toLower($musica) "
                "RETURN m LIMIT 1",
                musica=musica_nome
            )
        
        musica_record = result.single()
        if not musica_record:
            print(f"Música '{musica_nome}' não encontrada no banco")
            # Debug: mostrar algumas músicas disponíveis
            sample = session.run("MATCH (m:Musica) RETURN m.name LIMIT 5").data()
            print(f"Músicas disponíveis (amostra): {[r['m.name'] for r in sample]}")
            return jsonify({'success': False, 'message': 'Música não encontrada'})
        
        # Verificar se relacionamento já existe
        rel_exists = session.run(
            "MATCH (u:Usuario {nome: $userId})-[r:ESCUTOU]->(m:Musica) "
            "WHERE id(m) = $musicaId RETURN r",
            userId=user_id, musicaId=musica_record['m'].id
        ).single()
        
        if rel_exists:
            print(f"Relacionamento já existe - atualizando contador")
            session.run(
                "MATCH (u:Usuario {nome: $userId})-[r:ESCUTOU]->(m:Musica) "
                "WHERE id(m) = $musicaId "
                "SET r.vezes = COALESCE(r.vezes, 0) + 1, r.timestamp = datetime()",
                userId=user_id, musicaId=musica_record['m'].id
            )
        else:
            print(f"Criando novo relacionamento ESCUTOU")
            session.run(
                "MATCH (u:Usuario {nome: $userId}), (m:Musica) WHERE id(m) = $musicaId "
                "CREATE (u)-[r:ESCUTOU {vezes: 1, timestamp: datetime()}]->(m)",
                userId=user_id, musicaId=musica_record['m'].id
            )
        
        print(f"✓ Usuário {user_id} escutou '{musica_nome}'")
        return jsonify({'success': True})
    except Exception as e:
        print(f"Erro em escutar: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
    finally:
        session.close()

@app.route('/artista/<artista_nome>/musicas')
def artista_musicas(artista_nome):
    session = driver.session()
    try:
        print(f"=== ENDPOINT /artista/{artista_nome}/musicas ===")
        # Query simplificada - buscar músicas por artista
        result = session.run(
            "MATCH (m:Musica) WHERE toLower(m.artist) CONTAINS toLower($artista) "
            "RETURN m LIMIT 20",
            artista=artista_nome
        )
        
        musicas = []
        for record in result:
            m = record['m']
            musicas.append({
                'id': m.get('track_id', str(m.id)),
                'nome': m.get('name', 'Música sem nome'),
                'artista': m.get('artist', 'Artista desconhecido'),
                'preview_url': m.get('spotify_preview_url', '')
            })
        
        if len(musicas) == 0:
            return jsonify({'error': f'Artista {artista_nome} não encontrado'})
        
        print(f"Encontradas {len(musicas)} músicas para {artista_nome}")
        return jsonify({'musicas': musicas, 'total': len(musicas)})
    except Exception as e:
        print(f"Erro em artista_musicas: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

if __name__ == '__main__':
    print("=== SERVIDOR SIMPLES INICIADO ===")
    print("Servidor rodando em http://localhost:3000")
    print("Usuário de teste: Ana Silva")
    print("Endpoints disponíveis:")
    print("  GET  /health - Status da API")
    print("  GET  /buscar?musica=X&artista=Y - Buscar músicas")
    print("  POST /escutar/USER/MUSICA - Adicionar ao histórico")
    print("  GET  /minhas-musicas/USER - Ver histórico")
    print("  GET  /recomendacoes/USER - Recomendações")
    print("================================")
    app.run(host='0.0.0.0', port=3000, debug=True)