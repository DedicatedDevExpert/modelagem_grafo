const express = require('express');
const neo4j = require('neo4j-driver');
const cors = require('cors');
const path = require('path');

const app = express();
app.use(cors());
app.use(express.json());
app.use(express.static('.'));

const driver = neo4j.driver('bolt://localhost:7687', neo4j.auth.basic('neo4j', 'password'));

// Servir arquivos estáticos
app.get('/', (req, res) => {
  res.sendFile(path.join(__dirname, 'index.html'));
});

// Buscar músicas do usuário
app.get('/minhas-musicas/:userId', async (req, res) => {
  const session = driver.session();
  try {
    const result = await session.run(
      'MATCH (u:Usuario {nome: $userId})-[r:ESCUTOU]->(m:Musica)-[:CANTADA_POR]->(a:Artista) RETURN m, a, r ORDER BY r.timestamp DESC',
      { userId: req.params.userId }
    );
    
    const musicas = result.records.map(record => ({
      id: record.get('m').properties.id,
      nome: record.get('m').properties.nome,
      artista: record.get('a').properties.nome,
      preview_url: record.get('m').properties.preview_url,
      timestamp: record.get('r').properties.timestamp
    }));
    
    res.json(musicas);
  } catch (error) {
    res.status(500).json({ error: error.message });
  } finally {
    await session.close();
  }
});

// Registrar escuta
app.post('/escutar/:userId/:musicaId', async (req, res) => {
  const session = driver.session();
  try {
    await session.run(
      'MATCH (u:Usuario {nome: $userId}), (m:Musica {id: $musicaId}) MERGE (u)-[r:ESCUTOU]->(m) SET r.timestamp = datetime()',
      { userId: req.params.userId, musicaId: req.params.musicaId }
    );
    res.json({ success: true });
  } catch (error) {
    res.status(500).json({ error: error.message });
  } finally {
    await session.close();
  }
});

// Buscar músicas
app.get('/buscar', async (req, res) => {
  const { musica, artista } = req.query;
  const session = driver.session();
  try {
    let query = 'MATCH (m:Musica)-[:CANTADA_POR]->(a:Artista) WHERE 1=1';
    let params = {};
    
    if (musica) {
      query += ' AND toLower(m.nome) CONTAINS toLower($musica)';
      params.musica = musica;
    }
    if (artista) {
      query += ' AND toLower(a.nome) CONTAINS toLower($artista)';
      params.artista = artista;
    }
    
    query += ' RETURN m, a LIMIT 20';
    
    const result = await session.run(query, params);
    const musicas = result.records.map(record => ({
      id: record.get('m').properties.id,
      nome: record.get('m').properties.nome,
      artista: record.get('a').properties.nome,
      preview_url: record.get('m').properties.preview_url
    }));
    
    res.json(musicas);
  } catch (error) {
    res.status(500).json({ error: error.message });
  } finally {
    await session.close();
  }
});

// Recomendações
app.get('/recomendacoes/:userId', async (req, res) => {
  const session = driver.session();
  try {
    const result = await session.run(
      `MATCH (u:Usuario {nome: $userId})-[:ESCUTOU]->(m:Musica)-[:CANTADA_POR]->(a:Artista)
       MATCH (a)-[:CANTADA_POR]-(outras:Musica)
       WHERE NOT (u)-[:ESCUTOU]->(outras)
       RETURN outras, a
       ORDER BY rand() LIMIT 10`,
      { userId: req.params.userId }
    );
    
    const recomendacoes = result.records.map(record => ({
      id: record.get('outras').properties.id,
      nome: record.get('outras').properties.nome,
      artista: record.get('a').properties.nome,
      preview_url: record.get('outras').properties.preview_url
    }));
    
    res.json(recomendacoes);
  } catch (error) {
    res.status(500).json({ error: error.message });
  } finally {
    await session.close();
  }
});

// Buscar artistas
app.get('/artistas', async (req, res) => {
  const { nome } = req.query;
  const session = driver.session();
  try {
    const result = await session.run(
      'MATCH (a:Artista) WHERE toLower(a.nome) CONTAINS toLower($nome) RETURN a LIMIT 10',
      { nome: nome || '' }
    );
    
    const artistas = result.records.map(record => ({
      nome: record.get('a').properties.nome
    }));
    
    res.json(artistas);
  } catch (error) {
    res.status(500).json({ error: error.message });
  } finally {
    await session.close();
  }
});

const PORT = 3000;
app.listen(PORT, () => {
  console.log(`Servidor rodando em http://localhost:${PORT}`);
});