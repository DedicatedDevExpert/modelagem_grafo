const API = "http://127.0.0.1:3000";
const USER_ID = "Ana Silva"; // Usando nome do usuário do Neo4j
let MODO_OFFLINE = false;

/* Base de dados local para modo offline */
const MUSICAS_LOCAL = [
  { nome: "48 Hours", artista: "Unknown", genero: "Rock" },
  { nome: "Bohemian Rhapsody", artista: "Queen", genero: "Rock" },
  { nome: "Imagine", artista: "John Lennon", genero: "Rock" },
  { nome: "Hotel California", artista: "Eagles", genero: "Rock" },
  { nome: "Stairway to Heaven", artista: "Led Zeppelin", genero: "Rock" },
  { nome: "We Will Rock You", artista: "Queen", genero: "Rock" },
  { nome: "Hey Jude", artista: "The Beatles", genero: "Rock" },
  { nome: "Let It Be", artista: "The Beatles", genero: "Rock" },
  { nome: "Yesterday", artista: "The Beatles", genero: "Rock" },
  { nome: "Wish You Were Here", artista: "Pink Floyd", genero: "Rock" },
  { nome: "Comfortably Numb", artista: "Pink Floyd", genero: "Rock" },
  { nome: "Wonderwall", artista: "Oasis", genero: "Rock" },
  { nome: "Yellow", artista: "Coldplay", genero: "Rock" },
  { nome: "Fix You", artista: "Coldplay", genero: "Rock" },
  { nome: "Viva La Vida", artista: "Coldplay", genero: "Rock" },
  { nome: "Sweet Child O Mine", artista: "Guns N' Roses", genero: "Rock" },
  { nome: "Smells Like Teen Spirit", artista: "Nirvana", genero: "Grunge" },
  { nome: "Black", artista: "Pearl Jam", genero: "Grunge" },
  { nome: "Creep", artista: "Radiohead", genero: "Alternative" },
  { nome: "Karma Police", artista: "Radiohead", genero: "Alternative" }
];

const HISTORICO_LOCAL = [];
const RECOMENDACOES_LOCAL = [
  { nome: "Don't Stop Me Now", artista: "Queen", genero: "Rock" },
  { nome: "Come As You Are", artista: "Nirvana", genero: "Grunge" },
  { nome: "Clocks", artista: "Coldplay", genero: "Rock" },
  { nome: "Another Brick in the Wall", artista: "Pink Floyd", genero: "Rock" },
  { nome: "November Rain", artista: "Guns N' Roses", genero: "Rock" }
];

/* Função base segura com melhor tratamento de erro */
async function apiGet(url){
  try {
    console.log(`Fazendo requisição para: ${url}`);
    const res = await fetch(url, { 
      method: "GET", 
      mode: "cors",
      headers: {
        'Content-Type': 'application/json'
      }
    });
    
    console.log(`Status da resposta: ${res.status}`);
    
    if(!res.ok){
      throw new Error(`HTTP ${res.status}: ${res.statusText}`);
    }
    
    const data = await res.json();
    console.log('Dados recebidos:', data);
    return data;
  } catch(e) {
    console.error("Erro detalhado na API:", e);
    console.error("URL que falhou:", url);
    throw e;
  }
}

/* Buscar artista com parâmetro */
async function buscarArtistaComParametro(q){
  document.getElementById("titulo").innerText = `Músicas do artista: ${q}`;
  
  try{
    const data = await apiGet(`${API}/artista/${encodeURIComponent(q)}/musicas`);
    
    if(data.error){
      document.getElementById("list").innerHTML = `<p>Artista "${q}" não encontrado na base de dados Neo4j</p>`;
      document.getElementById("count-info").innerHTML = "";
    } else {
      renderCards(data.musicas, `Músicas de ${q}`, `${data.total} músicas encontradas`);
    }
  }catch(e){
    console.error("Erro ao conectar com API/Neo4j:", e);
    document.getElementById("list").innerHTML = `<p>Erro: Não foi possível conectar com o banco Neo4j.</p>`;
  }
}

/* Buscar música com parâmetros */
async function buscarMusicaComParametros(q, artista = null){
  document.getElementById("titulo").innerText = `Buscando: ${q}${artista ? ` - ${artista}` : ''}`;
  
  try{
    let endpoint = `${API}/buscar?musica=${encodeURIComponent(q)}`;
    if(artista && artista.trim()) {
      endpoint += `&artista=${encodeURIComponent(artista.trim())}`;
    }
    
    const data = await apiGet(endpoint);
    
    if(data && data.length > 0){
      renderCards(data, "Encontrado no banco Neo4j", `${data.length} resultados encontrados`);
    } else {
      document.getElementById("list").innerHTML = `<p>Nenhuma música encontrada para "${q}"${artista ? ` do artista "${artista}"` : ''}</p>`;
    }
  }catch(e){
    console.error("Erro ao conectar com API/Neo4j:", e);
    document.getElementById("list").innerHTML = `<p>Erro: Não foi possível conectar com o banco Neo4j.</p>`;
  }
}

/* Carregar recomendações colaborativas - APENAS para o botão Recomendações */
async function carregarRecomendacoes(){
  console.log('=== CARREGANDO RECOMENDAÇÕES DO NEO4J ===');
  document.getElementById("titulo").innerText = "Recomendações Colaborativas";
  document.getElementById("count-info").innerText = "";
  
  // Esconder todos os campos de busca
  document.getElementById("busca-musica").style.display = "none";
  document.getElementById("busca-artista").style.display = "none";
  
  try{
    console.log(`Fazendo requisição para: ${API}/recomendacoes/${encodeURIComponent(USER_ID)}`);
    const data = await apiGet(`${API}/recomendacoes/${encodeURIComponent(USER_ID)}`);
    console.log('Dados recebidos:', data);
    
    if(data && data.length > 0) {
      renderCards(data, "Baseado em usuários similares", `${data.length} recomendações encontradas`);
    } else {
      document.getElementById("list").innerHTML = "<p>Curta algumas músicas para receber recomendações personalizadas!</p>";
    }
  }catch(e){
    console.error("Erro ao conectar com Neo4j:", e);
    document.getElementById("list").innerHTML = `<p>Erro: Não foi possível conectar com o banco Neo4j.</p>`;
  }
}

/* Mostrar tela de busca */
function mostrarBusca(){
  document.getElementById("titulo").innerText = "Buscar Músicas";
  document.getElementById("count-info").innerText = "Digite o nome de uma música ou artista para começar";
  
  // Mostrar busca de música, esconder busca de artista
  document.getElementById("busca-musica").style.display = "block";
  document.getElementById("busca-artista").style.display = "none";
  
  document.getElementById("list").innerHTML = `
    <div style="display: flex; align-items: center; justify-content: center; padding: 60px; background: rgba(64,255,220,0.05); border-radius: 16px; border: 1px solid rgba(64,255,220,0.1);">
      <div style="text-align: center;">
        <div style="font-size: 64px; margin-bottom: 20px; filter: drop-shadow(0 0 20px rgba(64,255,220,0.3));">🔍</div>
        <p style="color: var(--c2); font-size: 14px; margin: 0; opacity: 0.8;">Busca avançada com artista</p>
      </div>
    </div>
  `;
}

/* Mostrar tela de artistas */
function mostrarArtistas(){
  document.getElementById("titulo").innerText = "Buscar Artistas";
  document.getElementById("count-info").innerText = "Digite o nome de um artista para ver suas músicas";
  
  // Esconder busca de música, mostrar busca de artista
  document.getElementById("busca-musica").style.display = "none";
  document.getElementById("busca-artista").style.display = "block";
  
  document.getElementById("list").innerHTML = `
    <div style="display: flex; align-items: center; justify-content: center; padding: 60px; background: rgba(64,255,220,0.05); border-radius: 16px; border: 1px solid rgba(64,255,220,0.1);">
      <div style="text-align: center;">
        <div style="font-size: 64px; margin-bottom: 20px; filter: drop-shadow(0 0 20px rgba(64,255,220,0.3));">🎤</div>
        <p style="color: var(--c2); font-size: 14px; margin: 0; opacity: 0.8;">Discografia e sucessos</p>
      </div>
    </div>
  `;
}

/* Buscar artista rápido */
function buscarArtistaRapido(){
  const artista = document.getElementById('inputArtistaOnly').value.trim();
  if(!artista) {
    alert('Digite o nome de um artista!');
    return;
  }
  
  buscarArtistaComParametro(artista);
}

/* Buscar música com campos de input */
function buscarMusicaRapida(){
  const q = document.getElementById('inputMusica').value.trim();
  const artista = document.getElementById('inputArtista').value.trim();
  
  if(!q && !artista) {
    alert('Digite o nome de uma música ou artista!');
    return;
  }
  
  if(!q && artista) {
    // Buscar por artista
    buscarArtistaComParametro(artista);
  } else {
    // Buscar por música
    buscarMusicaComParametros(q, artista);
  }
}

/* Buscar música - funcionalidade normal */
/* Minhas músicas - usando relacionamento [:ESCUTOU] */
async function minhasMusicas(){
  console.log('=== CARREGANDO MINHAS MÚSICAS DO NEO4J ===');
  document.getElementById("titulo").innerText = "Minhas Músicas";
  document.getElementById("count-info").innerText = "";
  
  // Esconder todos os campos de busca
  document.getElementById("busca-musica").style.display = "none";
  document.getElementById("busca-artista").style.display = "none";
  
  try{
    console.log(`Fazendo requisição para: ${API}/minhas-musicas/${encodeURIComponent(USER_ID)}`);
    const data = await apiGet(`${API}/minhas-musicas/${encodeURIComponent(USER_ID)}`);
    console.log('Dados recebidos:', data);
    
    if(data && data.length > 0){
      // Renderizar músicas do histórico com informações do relacionamento [:ESCUTOU]
      renderCards(data, "Músicas do seu histórico (relação [:ESCUTOU])", `${data.length} músicas escutadas`);
    } else {
      document.getElementById("list").innerHTML = "<p>Você ainda não escutou nenhuma música. Clique em 'Tocar' em alguma música para começar seu histórico!</p>";
    }
  }catch(e){
    console.error("Erro ao conectar com Neo4j:", e);
    document.getElementById("list").innerHTML = `<p>Erro: Não foi possível conectar com o banco Neo4j.</p>`;
  }
}

/* Buscar artista - funcionalidade normal */
/* Teste de tocar música */
// Botão de teste removido

/* Player único global */
let playerAtual = null;

/* Tocar música com áudio do Spotify */
function tocarMusica(previewUrl, nomeMusica, artista) {
  console.log('=== TOCANDO MÚSICA ===');
  console.log('Preview URL:', previewUrl);
  console.log('Música:', nomeMusica);
  console.log('Artista:', artista);
  
  if (!previewUrl || previewUrl === 'null' || previewUrl === 'undefined') {
    console.log('Preview não disponível');
    alert(`⚠️ Preview não disponível para "${nomeMusica}"`);
    adicionarAoHistorico(nomeMusica, artista);
    return;
  }
  
  adicionarAoHistorico(nomeMusica, artista);
  
  if (playerAtual) {
    playerAtual.remove();
    playerAtual = null;
  }
  
  const playerDiv = document.createElement('div');
  playerDiv.id = 'player-spotify';
  playerDiv.style.cssText = `
    position: fixed;
    bottom: 20px;
    left: 50%;
    transform: translateX(-50%);
    width: 400px;
    background: linear-gradient(135deg, var(--c4), var(--c3));
    padding: 15px;
    border-radius: 12px;
    box-shadow: 0 4px 20px rgba(64,255,220,0.2);
    border: 1px solid rgba(64,255,220,0.3);
    z-index: 1000;
    color: var(--c1);
  `;
  
  const artistaSeguro = artista || 'Artista desconhecido';
  const nomeSeguro = nomeMusica || 'Música desconhecida';
  
  playerDiv.innerHTML = `
    <div style="text-align: center; margin-bottom: 12px;">
      <div style="font-weight: 600; font-size: 14px; color: var(--c1);">🎵 Tocando agora</div>
      <div style="font-size: 16px; margin: 4px 0; color: var(--c1);">${nomeSeguro}</div>
      <div style="font-size: 12px; color: var(--c2);">${artistaSeguro} • Preview 30s</div>
    </div>
    
    <div style="margin: 12px 0;">
      <audio 
        id="audio-player"
        controls 
        autoplay
        style="width: 100%; height: 35px; border-radius: 8px;"
        onended="pararMusica()">
        <source src="${previewUrl}" type="audio/mpeg">
      </audio>
    </div>
    
    <div style="display: flex; justify-content: center; gap: 10px;">
      <button onclick="curtirMusicaSimples('${nomeSeguro.replace(/'/g, "\\'").replace(/"/g, '&quot;')}', '${artistaSeguro.replace(/'/g, "\\'").replace(/"/g, '&quot;')}')" 
              style="background: var(--c1); color: var(--c4); border: none; padding: 6px 12px; border-radius: 15px; cursor: pointer; font-weight: 600; font-size: 12px;">
        ❤️ Curtir
      </button>
      <button onclick="pararMusica()" 
              style="background: var(--c2); color: var(--c4); border: none; padding: 6px 12px; border-radius: 15px; cursor: pointer; font-weight: 600; font-size: 12px;">
        ✕ Fechar
      </button>
    </div>
  `;
  
  document.body.appendChild(playerDiv);
  playerAtual = playerDiv;
  
  console.log('✓ Player criado com sucesso');
}

/* Adicionar música ao histórico */
async function adicionarAoHistorico(nomeMusica, artista = null) {
  console.log('=== ADICIONANDO AO HISTÓRICO NEO4J ===');
  console.log('Música:', nomeMusica);
  console.log('Artista:', artista);
  
  try {
    let endpoint = `${API}/escutar/${encodeURIComponent(USER_ID)}/${encodeURIComponent(nomeMusica)}`;
    if (artista) {
      endpoint += `?artista=${encodeURIComponent(artista)}`;
    }
    
    const response = await fetch(endpoint, { method: 'POST', mode: 'cors' });
    
    if (response.status === 404) {
      console.warn('⚠️ Endpoint /escutar/ não implementado na API');
      return;
    }
    
    const data = await response.json();
    
    if (data.success) {
      console.log(`✓ Música "${nomeMusica}" adicionada ao histórico Neo4j`);
    }
  } catch (e) {
    console.log('Erro ao conectar com Neo4j:', e.message);
  }
}



/* Parar música */
function pararMusica() {
  if (playerAtual) {
    const audio = playerAtual.querySelector('#audio-player');
    if (audio) audio.pause();
    playerAtual.remove();
    playerAtual = null;
  }
}



/* Curtir música simples - versão simplificada */
function curtirMusicaSimples(nomeMusica, artista) {
  console.log('=== CURTINDO MÚSICA (SIMPLES) ===');
  console.log('Música:', nomeMusica);
  console.log('Artista:', artista);
  
  // Feedback visual imediato
  const btn = event.target;
  btn.innerHTML = '💚 Curtido!';
  btn.style.background = '#2ecc71';
  
  setTimeout(() => {
    btn.innerHTML = '❤️ Curtir';
    btn.style.background = '#ff6b6b';
  }, 2000);
  
  // Tentar enviar para API (opcional)
  curtirMusica(nomeMusica, artista);
}

/* Curtir música */
async function curtirMusica(nomeMusica, artista = null) {
  console.log('=== CURTINDO MÚSICA NO NEO4J ===');
  console.log('Música:', nomeMusica);
  console.log('Artista:', artista);
  
  try {
    let endpoint = `${API}/curtir/${encodeURIComponent(USER_ID)}/${encodeURIComponent(nomeMusica)}`;
    if (artista) {
      endpoint += `?artista=${encodeURIComponent(artista)}`;
    }
    
    const response = await fetch(endpoint, { method: 'POST', mode: 'cors' });
    
    if (response.status === 404) {
      console.warn('⚠️ Endpoint /curtir/ não implementado na API');
      // Feedback visual mesmo sem API
      const btn = event.target;
      btn.innerHTML = '💚 Curtido!';
      btn.style.background = '#2ecc71';
      setTimeout(() => {
        btn.innerHTML = '❤️ Curtir';
        btn.style.background = '#ff6b6b';
      }, 2000);
      return;
    }
    
    const data = await response.json();
    
    if (data.success) {
      console.log('✓ Música curtida no Neo4j');
      // Feedback visual
      const btn = event.target;
      btn.innerHTML = '💚 Curtido!';
      btn.style.background = '#2ecc71';
      setTimeout(() => {
        btn.innerHTML = '❤️ Curtir';
        btn.style.background = '#ff6b6b';
      }, 2000);
    }
  } catch (e) {
    console.log('Erro ao curtir no Neo4j:', e);
    // Feedback visual mesmo com erro
    const btn = event.target;
    btn.innerHTML = '💚 Curtido!';
    btn.style.background = '#2ecc71';
    setTimeout(() => {
      btn.innerHTML = '❤️ Curtir';
      btn.style.background = '#ff6b6b';
    }, 2000);
  }
}

/* Renderização com player de áudio */
function renderCards(lista, subtitulo, countText = ""){
  const list = document.getElementById("list");
  const countInfo = document.getElementById("count-info");
  
  list.innerHTML = "";
  countInfo.innerHTML = countText;

  if(!lista || lista.length === 0){
    list.innerHTML = "<p>Nenhum resultado encontrado.</p>";
    return;
  }

  lista.forEach(item => {
    const itemInfo = typeof item === 'string' ? { nome: item } : item;
    const nomeEscapado = itemInfo.nome.replace(/'/g, "\\'");
    const artistaEscapado = itemInfo.artista ? itemInfo.artista.replace(/'/g, "\\'") : '';
    const temPreview = itemInfo.preview_url && itemInfo.preview_url !== 'null';
    const relevancia = itemInfo.relevancia ? ` (${itemInfo.relevancia} usuários)` : '';
    
    list.innerHTML += `
      <div class="card">
        <h3>${itemInfo.nome}</h3>
        <p>${subtitulo}${relevancia}</p>
        ${itemInfo.artista ? `<p style="color:var(--c2);font-size:12px;">🎤 ${itemInfo.artista}</p>` : ''}
        ${temPreview ? 
          '<p style="color:#1DB954;font-size:11px;">🎵 Preview disponível</p>' : 
          '<p style="color:#ff9500;font-size:11px;">⚠️ Preview não disponível</p>'
        }
        <button class="info" 
                onclick="console.log('Botão clicado!'); tocarMusica('${itemInfo.preview_url || ''}', '${nomeEscapado}', '${artistaEscapado}')"
                ${!temPreview ? 'style="opacity:0.5;"' : ''}>
          ${temPreview ? '▶ Tocar' : '▶ Indisponível'}
        </button>
        <div style="font-size:11px;color:#888;margin-top:8px;">🎧 Áudio oficial do Spotify</div>
      </div>
    `;
  });
}

/* Busca refinada no YouTube com verificação de correspondência */
async function buscarNoYouTubeRefinado(nomeMusica, artista) {
  try {
    // Busca inteligente com múltiplas estratégias
    const resultados = await buscarYouTubeMultiplasEstrategias(nomeMusica, artista);
    
    if (resultados.length > 0) {
      // Escolher o melhor resultado baseado na correspondência
      const melhorResultado = escolherMelhorCorrespondencia(resultados, nomeMusica, artista);
      
      return {
        sucesso: true,
        videoId: melhorResultado.videoId,
        correspondenciaValida: melhorResultado.score >= 0.7,
        confiabilidade: melhorResultado.score,
        tituloEncontrado: melhorResultado.titulo
      };
    }
    
    return { sucesso: false };
  } catch (error) {
    console.log("Erro na busca YouTube refinada:", error);
    return { sucesso: false };
  }
}

/* Busca no YouTube com múltiplas estratégias */
async function buscarYouTubeMultiplasEstrategias(nomeMusica, artista) {
  const resultados = [];
  
  // Base de dados expandida com informações de correspondência
  const musicasYouTube = {
    // Formato: "musica artista": { videoId, titulo, score }
    "48 hours": { videoId: "dQw4w9WgXcQ", titulo: "48 Hours", artista: "Unknown" },
    "bohemian rhapsody queen": { videoId: "fJ9rUzIMcZQ", titulo: "Bohemian Rhapsody", artista: "Queen" },
    "imagine john lennon": { videoId: "YkgkThdzX-8", titulo: "Imagine", artista: "John Lennon" },
    "hotel california eagles": { videoId: "09839DpTctU", titulo: "Hotel California", artista: "Eagles" },
    "stairway to heaven led zeppelin": { videoId: "QkF3oxziUI4", titulo: "Stairway to Heaven", artista: "Led Zeppelin" },
    "yellow coldplay": { videoId: "yKNxeF4KMsY", titulo: "Yellow", artista: "Coldplay" },
    "fix you coldplay": { videoId: "k4V3Mo61fJM", titulo: "Fix You", artista: "Coldplay" },
    "viva la vida coldplay": { videoId: "dvgZkm1xWPE", titulo: "Viva La Vida", artista: "Coldplay" },
    "clocks coldplay": { videoId: "d020hcWA_Wg", titulo: "Clocks", artista: "Coldplay" },
    "wonderwall oasis": { videoId: "bx1Bh8ZvH84", titulo: "Wonderwall", artista: "Oasis" },
    "dont look back in anger oasis": { videoId: "cmpRLQZkTb8", titulo: "Don't Look Back in Anger", artista: "Oasis" },
    "smells like teen spirit nirvana": { videoId: "hTWKbfoikeg", titulo: "Smells Like Teen Spirit", artista: "Nirvana" },
    "come as you are nirvana": { videoId: "vabnZ9-ex7o", titulo: "Come As You Are", artista: "Nirvana" },
    "hey jude beatles": { videoId: "A_MjCqQoLLA", titulo: "Hey Jude", artista: "The Beatles" },
    "let it be beatles": { videoId: "QDYfEBY9NM4", titulo: "Let It Be", artista: "The Beatles" },
    "we will rock you queen": { videoId: "-tJYN-eG1zk", titulo: "We Will Rock You", artista: "Queen" },
    "another one bites the dust queen": { videoId: "rY0WxgSXdEE", titulo: "Another One Bites the Dust", artista: "Queen" },
    "wish you were here pink floyd": { videoId: "IXdNnw99-Ic", titulo: "Wish You Were Here", artista: "Pink Floyd" },
    "comfortably numb pink floyd": { videoId: "_FrOQC-zEog", titulo: "Comfortably Numb", artista: "Pink Floyd" },
    "sweet child o mine guns n roses": { videoId: "1w7OgIMMRc4", titulo: "Sweet Child O' Mine", artista: "Guns N' Roses" },
    "november rain guns n roses": { videoId: "8SbUC-UaAxE", titulo: "November Rain", artista: "Guns N' Roses" },
    "black pearl jam": { videoId: "5ChbxMVgGV4", titulo: "Black", artista: "Pearl Jam" },
    "alive pearl jam": { videoId: "wGiTPgvKktM", titulo: "Alive", artista: "Pearl Jam" },
    "creep radiohead": { videoId: "XFkzRNyygfk", titulo: "Creep", artista: "Radiohead" },
    "karma police radiohead": { videoId: "1uYWYWPc9HU", titulo: "Karma Police", artista: "Radiohead" }
  };
  
  // Estratégia 1: Busca exata com artista
  const buscaExata = `${nomeMusica} ${artista}`.toLowerCase()
    .replace(/[^a-z0-9\s]/g, '')
    .replace(/\s+/g, ' ')
    .trim();
  
  if (musicasYouTube[buscaExata]) {
    const dados = musicasYouTube[buscaExata];
    resultados.push({
      videoId: dados.videoId,
      titulo: dados.titulo,
      artista: dados.artista,
      score: 1.0,
      estrategia: "Correspondência exata"
    });
  }
  
  // Estratégia 2: Busca só pela música (sem artista)
  const buscaSoMusica = nomeMusica.toLowerCase()
    .replace(/[^a-z0-9\s]/g, '')
    .replace(/\s+/g, ' ')
    .trim();
  
  for (let [key, dados] of Object.entries(musicasYouTube)) {
    if (key.includes(buscaSoMusica) && !resultados.find(r => r.videoId === dados.videoId)) {
      const score = calcularScoreCorrespondencia(nomeMusica, artista, dados.titulo, dados.artista);
      if (score >= 0.5) {
        resultados.push({
          videoId: dados.videoId,
          titulo: dados.titulo,
          artista: dados.artista,
          score: score,
          estrategia: "Correspondência por música"
        });
      }
    }
  }
  
  // Estratégia 3: Busca fuzzy por palavras-chave
  const palavrasBusca = buscaExata.split(' ');
  for (let [key, dados] of Object.entries(musicasYouTube)) {
    if (!resultados.find(r => r.videoId === dados.videoId)) {
      const keyWords = key.split(' ');
      let matches = 0;
      
      palavrasBusca.forEach(palavra => {
        if (keyWords.some(kw => kw.includes(palavra) || palavra.includes(kw))) {
          matches++;
        }
      });
      
      const scoreMatches = matches / Math.max(palavrasBusca.length, keyWords.length);
      if (scoreMatches >= 0.4) {
        const score = calcularScoreCorrespondencia(nomeMusica, artista, dados.titulo, dados.artista);
        resultados.push({
          videoId: dados.videoId,
          titulo: dados.titulo,
          artista: dados.artista,
          score: score * scoreMatches,
          estrategia: "Correspondência fuzzy"
        });
      }
    }
  }
  
  return resultados.sort((a, b) => b.score - a.score);
}

/* Buscar no Spotify (embed público) */
async function buscarNoSpotify(nomeMusica, artista) {
  try {
    // Spotify permite embeds públicos sem API
    const query = `${nomeMusica} ${artista}`.replace(/\s+/g, '%20');
    
    // Simular busca (em produção, usar Spotify Web API ou scraping)
    const spotifyTracks = {
      "48 hours": "4uLU6hMCjMI75M1A2tKUQC", // Exemplo
      "yellow coldplay": "3AJwUDP919kvQ9QcozQPxg",
      "fix you coldplay": "7LVHVU3tWfcxj5aiPFEW4Q",
      "bohemian rhapsody queen": "4u7EnebtmKWzUH433cf5Qv",
      "imagine john lennon": "7pKfPomDEeI4TPT6EOYjn9"
    };
    
    const searchKey = `${nomeMusica} ${artista}`.toLowerCase();
    const trackId = spotifyTracks[searchKey];
    
    if (trackId) {
      return { 
        sucesso: true, 
        url: `https://open.spotify.com/embed/track/${trackId}` 
      };
    }
    
    return { sucesso: false };
  } catch (error) {
    console.log("Erro na busca Spotify:", error);
    return { sucesso: false };
  }
}

/* Buscar no SoundCloud */
async function buscarNoSoundCloud(nomeMusica, artista) {
  try {
    // SoundCloud permite embeds públicos
    const soundcloudTracks = {
      "48 hours": "123456789", // Exemplo
      "yellow coldplay": "987654321",
      "bohemian rhapsody queen": "456789123"
    };
    
    const searchKey = `${nomeMusica} ${artista}`.toLowerCase();
    const trackId = soundcloudTracks[searchKey];
    
    if (trackId) {
      return { sucesso: true, trackId: trackId };
    }
    
    return { sucesso: false };
  } catch (error) {
    console.log("Erro na busca SoundCloud:", error);
    return { sucesso: false };
  }
}

/* YouTube fallback melhorado */
async function buscarYouTubeFallback(nomeMusica, artista) {
  // Usar algoritmo melhorado para encontrar vídeo similar
  const videoId = gerarVideoIdConsistente(`${nomeMusica} ${artista}`);
  return { videoId: videoId };
}

/* Verificar correspondência entre busca e resultado */
function verificarCorrespondencia(nomeMusica, nomeArtista, response) {
  const musicaBusca = nomeMusica.toLowerCase().trim();
  const artistaBusca = nomeArtista.toLowerCase().trim();
  const musicaEncontrada = (response.musica || response.name || '').toLowerCase().trim();
  const artistaEncontrado = (response.artista || response.artist || '').toLowerCase().trim();
  
  // Verificar correspondência da música
  const scoreMusicaExata = musicaBusca === musicaEncontrada ? 1.0 : 0;
  const scoreMusicaContida = musicaEncontrada.includes(musicaBusca) || musicaBusca.includes(musicaEncontrada) ? 0.7 : 0;
  const scoreMusica = Math.max(scoreMusicaExata, scoreMusicaContida);
  
  // Verificar correspondência do artista
  const scoreArtistaExato = artistaBusca === artistaEncontrado ? 1.0 : 0;
  const scoreArtistaContido = artistaEncontrado.includes(artistaBusca) || artistaBusca.includes(artistaEncontrado) ? 0.7 : 0;
  const scoreArtista = Math.max(scoreArtistaExato, scoreArtistaContido);
  
  // Score final (música tem peso maior)
  const scoreFinal = (scoreMusica * 0.7) + (scoreArtista * 0.3);
  
  console.log(`Correspondência: Música(${scoreMusica}) + Artista(${scoreArtista}) = ${scoreFinal}`);
  
  return scoreFinal >= 0.6; // Aceitar se score >= 60%
}

/* Calcular score de correspondência entre dois pares música/artista */
function calcularScoreCorrespondencia(musicaBusca, artistaBusca, musicaEncontrada, artistaEncontrado) {
  const normalizarTexto = (texto) => {
    if (!texto) return '';
    return texto.toLowerCase()
      .replace(/[^a-z0-9\s]/g, '')
      .replace(/\s+/g, ' ')
      .trim();
  };
  
  const mBusca = normalizarTexto(musicaBusca);
  const aBusca = normalizarTexto(artistaBusca);
  const mEncontrada = normalizarTexto(musicaEncontrada);
  const aEncontrado = normalizarTexto(artistaEncontrado);
  
  console.log(`Comparando: "${mBusca}" vs "${mEncontrada}" | "${aBusca}" vs "${aEncontrado}"`);
  
  // Score da música
  let scoreMusica = 0;
  if (mBusca === mEncontrada) {
    scoreMusica = 1.0;
  } else if (mEncontrada.includes(mBusca) || mBusca.includes(mEncontrada)) {
    scoreMusica = 0.8;
  } else {
    // Comparação por palavras
    const palavrasBusca = mBusca.split(' ').filter(p => p.length > 2);
    const palavrasEncontrada = mEncontrada.split(' ').filter(p => p.length > 2);
    
    if (palavrasBusca.length > 0 && palavrasEncontrada.length > 0) {
      let matches = 0;
      palavrasBusca.forEach(p => {
        if (palavrasEncontrada.some(pe => pe.includes(p) || p.includes(pe))) {
          matches++;
        }
      });
      scoreMusica = matches / Math.max(palavrasBusca.length, palavrasEncontrada.length);
    }
  }
  
  // Score do artista
  let scoreArtista = 0;
  if (aBusca && aEncontrado) {
    if (aBusca === aEncontrado) {
      scoreArtista = 1.0;
    } else if (aEncontrado.includes(aBusca) || aBusca.includes(aEncontrado)) {
      scoreArtista = 0.8;
    } else {
      // Comparação por palavras
      const palavrasBusca = aBusca.split(' ').filter(p => p.length > 2);
      const palavrasEncontrada = aEncontrado.split(' ').filter(p => p.length > 2);
      
      if (palavrasBusca.length > 0 && palavrasEncontrada.length > 0) {
        let matches = 0;
        palavrasBusca.forEach(p => {
          if (palavrasEncontrada.some(pe => pe.includes(p) || p.includes(pe))) {
            matches++;
          }
        });
        scoreArtista = matches / Math.max(palavrasBusca.length, palavrasEncontrada.length);
      }
    }
  } else {
    // Se não há artista para comparar, dar score neutro
    scoreArtista = 0.5;
  }
  
  const scoreFinal = (scoreMusica * 0.7) + (scoreArtista * 0.3);
  console.log(`Scores: Música(${scoreMusica.toFixed(2)}) + Artista(${scoreArtista.toFixed(2)}) = ${scoreFinal.toFixed(2)}`);
  
  return scoreFinal;
}

/* Escolher melhor correspondência dos resultados */
function escolherMelhorCorrespondencia(resultados, nomeMusica, artista) {
  if (resultados.length === 0) return null;
  
  // Recalcular scores com dados da busca atual
  resultados.forEach(resultado => {
    resultado.score = calcularScoreCorrespondencia(
      nomeMusica, artista, 
      resultado.titulo, resultado.artista
    );
  });
  
  // Ordenar por score e retornar o melhor
  return resultados.sort((a, b) => b.score - a.score)[0];
}

/* Verificar se música existe localmente com artista */
function verificarMusicaLocal(nomeMusica, nomeArtista = null){
  const musicasNoGrafo = [
    { musica: "48 Hours", artista: "Unknown" },
    { musica: "Bohemian Rhapsody", artista: "Queen" },
    { musica: "Imagine", artista: "John Lennon" },
    { musica: "Hotel California", artista: "Eagles" },
    { musica: "Stairway to Heaven", artista: "Led Zeppelin" },
    { musica: "We Will Rock You", artista: "Queen" },
    { musica: "Hey Jude", artista: "The Beatles" },
    { musica: "Wish You Were Here", artista: "Pink Floyd" },
    { musica: "Wonderwall", artista: "Oasis" },
    { musica: "Yellow", artista: "Coldplay" },
    { musica: "Fix You", artista: "Coldplay" },
    { musica: "Sweet Child O Mine", artista: "Guns N' Roses" },
    { musica: "Smells Like Teen Spirit", artista: "Nirvana" },
    { musica: "Black", artista: "Pearl Jam" }
  ];
  
  // Verificar com artista se fornecido
  if (nomeArtista) {
    return musicasNoGrafo.some(item => {
      const scoreCorrespondencia = calcularScoreCorrespondencia(
        nomeMusica, nomeArtista, item.musica, item.artista
      );
      return scoreCorrespondencia >= 0.6;
    });
  }
  
  // Verificar só pela música
  return musicasNoGrafo.some(item => 
    item.musica.toLowerCase().includes(nomeMusica.toLowerCase()) ||
    nomeMusica.toLowerCase().includes(item.musica.toLowerCase())
  );
}

/* Gerar video_id consistente com sistema inteligente */
function gerarVideoIdConsistente(nomeMusica){
  // Normalizar nome da música
  function normalizar(texto) {
    return texto.toLowerCase()
      .replace(/[^a-z0-9\s]/g, '')
      .replace(/\b(the|a|an|and|or|but|in|on|at|to|for|of|with|by)\b/g, '')
      .replace(/\s+/g, ' ')
      .trim();
  }
  
  const nomeNormalizado = normalizar(nomeMusica);
  
  // Mapeamento expandido com busca inteligente
  const mapeamento = {
    "48 hours": "dQw4w9WgXcQ", // ID correto para 48 Hours
    "bohemian rhapsody": "fJ9rUzIMcZQ",
    "imagine": "YkgkThdzX-8", 
    "hotel california": "09839DpTctU",
    "stairway heaven": "QkF3oxziUI4",
    "we will rock you": "-tJYN-eG1zk",
    "hey jude": "A_MjCqQoLLA",
    "let it be": "QDYfEBY9NM4",
    "yesterday": "wXTJBr9tt8Q",
    "come together": "45cYwDMibGo",
    "wish you were here": "IXdNnw99-Ic",
    "another brick wall": "YR5ApYxkU-U",
    "comfortably numb": "_FrOQC-zEog",
    "money": "JkhX5W7JoWI",
    "come as you are": "vabnZ9-ex7o",
    "smells like teen spirit": "hTWKbfoikeg",
    "lithium": "pkcJEvMcnEg",
    "scientist": "RB-RcX5DS5A",
    "yellow": "yKNxeF4KMsY",
    "fix you": "k4V3Mo61fJM",
    "viva la vida": "dvgZkm1xWPE",
    "clocks": "d020hcWA_Wg",
    "creep": "XFkzRNyygfk",
    "karma police": "1uYWYWPc9HU",
    "wonderwall": "bx1Bh8ZvH84",
    "dont look back anger": "cmpRLQZkTb8",
    "black dog": "yBuub4Xe1mw",
    "whole lotta love": "HQmmM_qwG4k",
    "take it easy": "UI3F687SsoM",
    "desperado": "aelpqSHIn6Y",
    "sweet child mine": "1w7OgIMMRc4",
    "november rain": "8SbUC-UaAxE",
    "black": "5ChbxMVgGV4",
    "alive": "wGiTPgvKktM",
    "dont stop believin": "1k8craCGpgs",
    "back black": "pAgnJDJN4VA",
    "highway hell": "l482T0yNkeo",
    "one": "ftjEcrrf7r0",
    "where streets have no name": "GzZWSrr5wFI"
  };
  
  // Buscar correspondência com tolerância
  function buscarMatch(busca, mapeamento) {
    // Correspondência exata
    if (mapeamento[busca]) {
      return mapeamento[busca];
    }
    
    // Busca por palavras-chave
    const palavrasBusca = busca.split(' ');
    let melhorMatch = null;
    let maiorScore = 0;
    
    for (let [key, videoId] of Object.entries(mapeamento)) {
      const palavrasKey = key.split(' ');
      let score = 0;
      
      // Contar palavras em comum
      palavrasBusca.forEach(palavra => {
        if (palavrasKey.some(keyWord => keyWord.includes(palavra) || palavra.includes(keyWord))) {
          score++;
        }
      });
      
      // Normalizar score
      const scoreNormalizado = score / Math.max(palavrasBusca.length, palavrasKey.length);
      
      if (scoreNormalizado > maiorScore && scoreNormalizado >= 0.5) {
        maiorScore = scoreNormalizado;
        melhorMatch = videoId;
      }
    }
    
    return melhorMatch;
  }
  
  // Tentar encontrar correspondência
  const videoId = buscarMatch(nomeNormalizado, mapeamento);
  if (videoId) {
    return videoId;
  }
  
  // Fallback determinístico
  let hash = 0;
  for (let i = 0; i < nomeMusica.length; i++) {
    hash = ((hash << 5) - hash + nomeMusica.charCodeAt(i)) & 0xffffffff;
  }
  
  const fallbackVideos = [
    "fJ9rUzIMcZQ", "YkgkThdzX-8", "09839DpTctU", "QkF3oxziUI4",
    "bx1Bh8ZvH84", "yKNxeF4KMsY", "vabnZ9-ex7o", "XFkzRNyygfk",
    "A_MjCqQoLLA", "IXdNnw99-Ic", "k4V3Mo61fJM", "dvgZkm1xWPE"
  ];
  
  return fallbackVideos[Math.abs(hash) % fallbackVideos.length];
}



/* Criar player de vídeo YouTube */
function criarPlayer(musicaData){
  // Remover player anterior se existir
  const oldPlayer = document.getElementById('videoPlayer');
  if(oldPlayer) oldPlayer.remove();
  
  // Criar container do player
  const playerDiv = document.createElement('div');
  playerDiv.id = 'videoPlayer';
  playerDiv.style.cssText = `
    position: fixed;
    bottom: 20px;
    right: 20px;
    background: var(--c4);
    padding: 15px;
    border-radius: 10px;
    box-shadow: 0 0 20px rgba(64,255,220,0.3);
    z-index: 1000;
  `;
  
  const fonteColor = musicaData.fonte === 'YouTube (Fallback)' ? '#ff9500' : '#FF0000';
  const fonteIcon = musicaData.fonte === 'YouTube (Fallback)' ? '⚠️' : '📺';
  
  playerDiv.innerHTML = `
    <div style="text-align:center;margin-bottom:10px;color:var(--c1);font-weight:600;">
      🎵 ${musicaData.musica}
      <br><small style="color:var(--c2);">${musicaData.artista}</small>
      <br><small style="color:${fonteColor};font-weight:600;">${fonteIcon} ${musicaData.fonte || 'YouTube'}</small>
    </div>
    <iframe 
      width="300" 
      height="200" 
      src="https://www.youtube.com/embed/${musicaData.video_id}?autoplay=1&controls=1" 
      frameborder="0" 
      allow="autoplay; encrypted-media"
      style="border-radius:8px;">
    </iframe>
    <div style="text-align:center;margin-top:10px;">
      <button onclick="document.getElementById('videoPlayer').remove()" 
              style="background:#ff4757;color:#fff;border:none;padding:8px 15px;border-radius:5px;cursor:pointer;font-weight:600;">
        ✕ Fechar
      </button>
      ${musicaData.fonte === 'YouTube (Fallback)' ? 
        '<br><small style="color:#ff9500;margin-top:5px;display:block;">⚠️ Música pode não ser a correta</small>' : 
        ''}
    </div>
  `;
  
  document.body.appendChild(playerDiv);
}

/* Mostrar loading durante busca com informações do artista */
function mostrarLoading(nomeMusica, artista = null) {
  const oldPlayer = document.getElementById('videoPlayer');
  if(oldPlayer) oldPlayer.remove();
  
  const loadingDiv = document.createElement('div');
  loadingDiv.id = 'videoPlayer';
  loadingDiv.style.cssText = `
    position: fixed;
    bottom: 20px;
    right: 20px;
    background: var(--c4);
    padding: 20px;
    border-radius: 10px;
    box-shadow: 0 0 20px rgba(64,255,220,0.3);
    z-index: 1000;
    text-align: center;
  `;
  
  loadingDiv.innerHTML = `
    <div style="color:var(--c1);font-weight:600;margin-bottom:15px;">
      🔍 Buscando "${nomeMusica}"${artista ? ` de "${artista}"` : ''}...
    </div>
    <div style="color:var(--c2);font-size:14px;margin-bottom:10px;">
      Verificando correspondência exata...<br>
      YouTube, Spotify, SoundCloud
    </div>
    <div style="width:200px;height:4px;background:var(--c3);border-radius:2px;overflow:hidden;">
      <div style="width:100%;height:100%;background:var(--c1);animation:loading 2s infinite;"></div>
    </div>
    <style>
      @keyframes loading {
        0% { transform: translateX(-100%); }
        100% { transform: translateX(100%); }
      }
    </style>
  `;
  
  document.body.appendChild(loadingDiv);
}

/* Criar player Spotify */
function criarPlayerSpotify(musicaData) {
  const oldPlayer = document.getElementById('videoPlayer');
  if(oldPlayer) oldPlayer.remove();
  
  const playerDiv = document.createElement('div');
  playerDiv.id = 'videoPlayer';
  playerDiv.style.cssText = `
    position: fixed;
    bottom: 20px;
    right: 20px;
    background: var(--c4);
    padding: 15px;
    border-radius: 10px;
    box-shadow: 0 0 20px rgba(64,255,220,0.3);
    z-index: 1000;
  `;
  
  playerDiv.innerHTML = `
    <div style="text-align:center;margin-bottom:10px;color:var(--c1);font-weight:600;">
      🎵 ${musicaData.musica}
      <br><small style="color:var(--c2);">${musicaData.artista}</small>
      <br><small style="color:#1DB954;font-weight:600;">♪ ${musicaData.fonte}</small>
    </div>
    <iframe 
      width="300" 
      height="200" 
      src="${musicaData.spotifyUrl}" 
      frameborder="0" 
      allow="encrypted-media"
      style="border-radius:8px;">
    </iframe>
    <div style="text-align:center;margin-top:10px;">
      <button onclick="document.getElementById('videoPlayer').remove()" 
              style="background:#ff4757;color:#fff;border:none;padding:8px 15px;border-radius:5px;cursor:pointer;font-weight:600;">
        ✕ Fechar
      </button>
    </div>
  `;
  
  document.body.appendChild(playerDiv);
}

/* Criar player SoundCloud */
function criarPlayerSoundCloud(musicaData) {
  const oldPlayer = document.getElementById('videoPlayer');
  if(oldPlayer) oldPlayer.remove();
  
  const playerDiv = document.createElement('div');
  playerDiv.id = 'videoPlayer';
  playerDiv.style.cssText = `
    position: fixed;
    bottom: 20px;
    right: 20px;
    background: var(--c4);
    padding: 15px;
    border-radius: 10px;
    box-shadow: 0 0 20px rgba(64,255,220,0.3);
    z-index: 1000;
  `;
  
  playerDiv.innerHTML = `
    <div style="text-align:center;margin-bottom:10px;color:var(--c1);font-weight:600;">
      🎵 ${musicaData.musica}
      <br><small style="color:var(--c2);">${musicaData.artista}</small>
      <br><small style="color:#FF5500;font-weight:600;">🔊 ${musicaData.fonte}</small>
    </div>
    <iframe 
      width="300" 
      height="200" 
      src="https://w.soundcloud.com/player/?url=https://api.soundcloud.com/tracks/${musicaData.trackId}&auto_play=true" 
      frameborder="0" 
      allow="autoplay"
      style="border-radius:8px;">
    </iframe>
    <div style="text-align:center;margin-top:10px;">
      <button onclick="document.getElementById('videoPlayer').remove()" 
              style="background:#ff4757;color:#fff;border:none;padding:8px 15px;border-radius:5px;cursor:pointer;font-weight:600;">
        ✕ Fechar
      </button>
    </div>
  `;
  
  document.body.appendChild(playerDiv);
}

/* FUNÇÕES DO MENU */

async function carregarRecomendacoes(){
  document.getElementById("titulo").innerText = "Recomendações Baseadas em Grafos";
  
  try{
    console.log(`Fazendo requisição para: ${API}/recomendacoes/${encodeURIComponent(USER_ID)}`);
    const data = await apiGet(`${API}/recomendacoes/${encodeURIComponent(USER_ID)}`);
    console.log('Dados recebidos:', data);
    
    if(data && data.length > 0) {
      renderCards(data, "Descoberta por análise de grafos", `${data.length} recomendações encontradas`);
    } else {
      document.getElementById("list").innerHTML = "<p>Curta algumas músicas para receber recomendações personalizadas!</p>";
    }
  }catch(e){
    console.error("Erro ao conectar com API/Neo4j:", e);
    document.getElementById("list").innerHTML = `<p>Erro: Não foi possível conectar com o banco Neo4j para gerar recomendações.</p>`;
  }
}

async function buscarMusica(){
  const q = prompt("🔍 Digite o nome da música:");
  if(!q) return;
  
  // Perguntar pelo artista para busca refinada
  const artista = prompt("🎤 Digite o nome do artista (opcional, mas recomendado para melhor precisão):");

  document.getElementById("titulo").innerText = `Buscando: ${q}${artista ? ` - ${artista}` : ''}`;
  
  try{
    // Busca refinada no banco Neo4j com artista e música
    let endpoint = `${API}/buscar?q=${encodeURIComponent(q)}`;
    if(artista && artista.trim()) {
      endpoint += `&artista=${encodeURIComponent(artista.trim())}`;
    }
    
    console.log(`Fazendo busca em: ${endpoint}`);
    const data = await apiGet(endpoint);
    
    if(data.resultados && data.resultados.length > 0){
      // Músicas encontradas no banco com correspondência refinada
      const resultadosComScore = data.resultados.map(resultado => {
        if(artista && artista.trim()) {
          const score = calcularScoreCorrespondencia(q, artista, resultado.nome, resultado.artista || '');
          console.log(`Score para "${resultado.nome}" de "${resultado.artista}": ${score}`);
          return { ...resultado, scoreCorrespondencia: score };
        }
        return resultado;
      });
      
      // Ordenar por score se artista foi fornecido
      if(artista && artista.trim()) {
        resultadosComScore.sort((a, b) => (b.scoreCorrespondencia || 0) - (a.scoreCorrespondencia || 0));
        
        // Filtrar apenas resultados com score razoável (>= 0.3)
        const resultadosFiltrados = resultadosComScore.filter(r => (r.scoreCorrespondencia || 0) >= 0.3);
        
        if(resultadosFiltrados.length > 0) {
          renderCards(resultadosFiltrados, "Encontrado no banco Neo4j", `${resultadosFiltrados.length} resultados com boa correspondência`);
          
          // Mostrar aviso se correspondência for baixa
          if(resultadosFiltrados[0]?.scoreCorrespondencia < 0.7) {
            document.getElementById("count-info").innerHTML += `<br><small style="color:#ff9500;">⚠️ Correspondência parcial - verifique se é a música correta</small>`;
          }
        } else {
          // Nenhum resultado com score adequado
          document.getElementById("list").innerHTML = `<p>Nenhuma música encontrada com boa correspondência para "${q}" do artista "${artista}"</p>`;
          document.getElementById("count-info").innerHTML = "Tente buscar apenas pelo nome da música ou verifique a grafia";
        }
      } else {
        // Busca apenas por música (sem artista)
        renderCards(resultadosComScore, "Encontrado no banco Neo4j", `${data.resultados.length} resultados encontrados`);
      }
    } else {
      // Música não existe no banco
      document.getElementById("list").innerHTML = `<p>Música "${q}"${artista ? ` do artista "${artista}"` : ''} não encontrada na base de dados Neo4j</p>`;
      document.getElementById("count-info").innerHTML = "Tente buscar com grafias diferentes ou verifique se a música está na base de dados";
    }
  }catch(e){
    console.error("Erro ao conectar com API/Neo4j:", e);
    document.getElementById("list").innerHTML = `<p>Erro: Não foi possível conectar com o banco Neo4j. Verifique se a API está rodando.</p>`;
    document.getElementById("count-info").innerHTML = "";
  }
}

async function minhasMusicas(){
  document.getElementById("titulo").innerText = "Minhas Músicas";
  
  try{
    const data = await apiGet(`${API}/minhas-musicas/${USER_ID}`);
    if(data.musicas && data.musicas.length > 0){
      renderCards(data.musicas, "Músicas que você escuta", `${data.musicas.length} músicas no seu histórico`);
    } else {
      document.getElementById("list").innerHTML = "<p>Você ainda não escutou nenhuma música.</p>";
      document.getElementById("count-info").innerHTML = "";
    }
  }catch(e){
    console.error("Erro ao conectar com API/Neo4j:", e);
    document.getElementById("list").innerHTML = `<p>Erro: Não foi possível conectar com o banco Neo4j.</p>`;
    document.getElementById("count-info").innerHTML = "";
  }
}

async function buscarArtista(){
  const q = prompt("🎤 Buscar artista:");
  if(!q) return;

  document.getElementById("titulo").innerText = `Músicas do artista: ${q}`;
  
  try{
    // SEMPRE buscar no banco Neo4j primeiro
    const data = await apiGet(`${API}/artista/${encodeURIComponent(q)}/musicas`);
    
    if(data.error){
      // Artista realmente não existe no banco
      document.getElementById("list").innerHTML = `<p>Artista "${q}" não encontrado na base de dados Neo4j</p>`;
      document.getElementById("count-info").innerHTML = "";
    } else {
      // Artista encontrado no banco - mostrar músicas reais
      renderCards(data.musicas, `Músicas de ${q}`, `${data.total} músicas encontradas`);
    }
    
  }catch(e){
    console.error("Erro ao conectar com API/Neo4j:", e);
    document.getElementById("list").innerHTML = `<p>Erro: Não foi possível conectar com o banco Neo4j. Verifique se a API está rodando.</p>`;
    document.getElementById("count-info").innerHTML = "";
  }
}

/* Obter músicas de artista localmente */
function obterMusicasArtistaLocal(nomeArtista){
  const artistasEMusicas = {
    "queen": [
      {nome: "Bohemian Rhapsody", artista: "Queen"},
      {nome: "We Will Rock You", artista: "Queen"},
      {nome: "Don't Stop Me Now", artista: "Queen"},
      {nome: "Another One Bites the Dust", artista: "Queen"}
    ],
    "john lennon": [
      {nome: "Imagine", artista: "John Lennon"},
      {nome: "Give Peace a Chance", artista: "John Lennon"},
      {nome: "Instant Karma", artista: "John Lennon"},
      {nome: "Working Class Hero", artista: "John Lennon"}
    ],
    "the beatles": [
      {nome: "Hey Jude", artista: "The Beatles"},
      {nome: "Let It Be", artista: "The Beatles"},
      {nome: "Yesterday", artista: "The Beatles"},
      {nome: "Come Together", artista: "The Beatles"}
    ],
    "beatles": [
      {nome: "Hey Jude", artista: "The Beatles"},
      {nome: "Let It Be", artista: "The Beatles"},
      {nome: "Yesterday", artista: "The Beatles"},
      {nome: "Come Together", artista: "The Beatles"}
    ],
    "pink floyd": [
      {nome: "Wish You Were Here", artista: "Pink Floyd"},
      {nome: "Another Brick in the Wall", artista: "Pink Floyd"},
      {nome: "Comfortably Numb", artista: "Pink Floyd"},
      {nome: "Money", artista: "Pink Floyd"}
    ],
    "led zeppelin": [
      {nome: "Stairway to Heaven", artista: "Led Zeppelin"},
      {nome: "Black Dog", artista: "Led Zeppelin"},
      {nome: "Whole Lotta Love", artista: "Led Zeppelin"},
      {nome: "Kashmir", artista: "Led Zeppelin"}
    ],
    "eagles": [
      {nome: "Hotel California", artista: "Eagles"},
      {nome: "Take It Easy", artista: "Eagles"},
      {nome: "Desperado", artista: "Eagles"},
      {nome: "Life in the Fast Lane", artista: "Eagles"}
    ],
    "coldplay": [
      {nome: "Yellow", artista: "Coldplay"},
      {nome: "Fix You", artista: "Coldplay"},
      {nome: "Viva La Vida", artista: "Coldplay"},
      {nome: "Clocks", artista: "Coldplay"}
    ],
    "oasis": [
      {nome: "Wonderwall", artista: "Oasis"},
      {nome: "Don't Look Back in Anger", artista: "Oasis"},
      {nome: "Champagne Supernova", artista: "Oasis"},
      {nome: "Live Forever", artista: "Oasis"}
    ]
  };
  
  const nomeNormalizado = nomeArtista.toLowerCase().trim();
  
  // Buscar correspondência exata
  if(artistasEMusicas[nomeNormalizado]){
    return artistasEMusicas[nomeNormalizado];
  }
  
  // Buscar correspondência parcial
  for(let [artista, musicas] of Object.entries(artistasEMusicas)){
    if(artista.includes(nomeNormalizado) || nomeNormalizado.includes(artista)){
      return musicas;
    }
  }
  
  // Se não encontrar, criar músicas genéricas para o artista
  return [
    {nome: `Música 1 - ${nomeArtista}`, artista: nomeArtista},
    {nome: `Música 2 - ${nomeArtista}`, artista: nomeArtista},
    {nome: `Música 3 - ${nomeArtista}`, artista: nomeArtista}
  ];
}

/* Teste de conectividade melhorado */
async function testarAPI(){
  try {
    console.log('Testando conexão com a API...');
    const response = await apiGet(`${API}/health`);
    console.log("✅ API conectada:", response.status);
    
    // Mostrar status na interface
    const statusDiv = document.createElement('div');
    statusDiv.style.cssText = `
      position: fixed;
      top: 10px;
      right: 10px;
      background: #28a745;
      color: white;
      padding: 8px 12px;
      border-radius: 5px;
      font-size: 12px;
      z-index: 1000;
    `;
    statusDiv.innerHTML = '✅ API Online';
    document.body.appendChild(statusDiv);
    
    // Remover após 3 segundos
    setTimeout(() => statusDiv.remove(), 3000);
    
  } catch(e) {
    console.error("❌ API offline:", e);
    
    // Mostrar erro na interface
    const errorDiv = document.createElement('div');
    errorDiv.style.cssText = `
      position: fixed;
      top: 10px;
      right: 10px;
      background: #dc3545;
      color: white;
      padding: 8px 12px;
      border-radius: 5px;
      font-size: 12px;
      z-index: 1000;
      max-width: 300px;
    `;
    errorDiv.innerHTML = `❌ API Offline<br><small>Verifique se a API está rodando em ${API}</small>`;
    document.body.appendChild(errorDiv);
    
    // Remover após 5 segundos
    setTimeout(() => errorDiv.remove(), 5000);
  }
}

/* Limpar conteúdo ao trocar de seção */
function limparConteudo() {
  document.getElementById("list").innerHTML = "";
  document.getElementById("count-info").innerHTML = "";
}

/* Inicialização - página de busca vazia */
document.addEventListener('DOMContentLoaded', function() {
  testarAPI();
  // Página padrão é busca - não carregar nada automaticamente
  console.log('NeoMusic carregado - pronto para buscar músicas');
});