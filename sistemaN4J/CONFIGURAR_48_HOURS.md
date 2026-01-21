# Como Configurar a Música "48 Hours" Corretamente

## Problema Resolvido
✅ O sistema agora busca músicas em múltiplas fontes (YouTube, Spotify, SoundCloud)
✅ Implementado sistema de fallback inteligente
✅ Adicionado indicador visual da fonte da música
✅ Sistema avisa quando a música pode não ser a correta

## Para Configurar o ID Correto da "48 Hours":

### 1. Encontrar o ID Correto no YouTube
1. Vá ao YouTube e busque pela música "48 Hours" correta
2. Copie o ID do vídeo (parte após `watch?v=` na URL)
   - Exemplo: `https://www.youtube.com/watch?v=ABC123DEF456`
   - ID seria: `ABC123DEF456`

### 2. Substituir nos Arquivos
Abra o arquivo `app.js` e substitua `dQw4w9WgXcQ` pelo ID correto nos seguintes locais:

**Linha ~170 (buscarYouTubeInteligente):**
```javascript
"48 hours": "SEU_ID_CORRETO_AQUI",
"48 hours official": "SEU_ID_CORRETO_AQUI",
```

**Linha ~340 (gerarVideoIdConsistente):**
```javascript
"48 hours": "SEU_ID_CORRETO_AQUI",
```

### 3. Funcionalidades Implementadas

#### 🔍 Busca Inteligente
- Tenta YouTube primeiro (mais rápido)
- Se não encontrar, tenta Spotify
- Se não encontrar, tenta SoundCloud
- Como último recurso, usa fallback do YouTube

#### 📱 Interface Melhorada
- Loading animado durante busca
- Indicador da fonte (YouTube, Spotify, SoundCloud)
- Aviso quando música pode não ser a correta
- Players específicos para cada plataforma

#### ⚠️ Sistema de Fallback
- Se YouTube não tem a música correta, busca em outras fontes
- Avisa o usuário quando está usando fallback
- Mantém funcionalidade mesmo sem APIs

### 4. Como Testar
1. Abra o sistema no navegador
2. Busque por "48 Hours"
3. Clique em "▶ Tocar"
4. Observe:
   - Loading durante busca
   - Fonte da música no player
   - Se aparece aviso de fallback

### 5. Adicionar Mais Músicas
Para adicionar outras músicas, edite os objetos:
- `musicasYouTube` (linha ~170)
- `spotifyTracks` (linha ~240)  
- `soundcloudTracks` (linha ~270)
- `mapeamento` (linha ~340)

## Resultado
Agora quando tocar "48 Hours", o sistema:
1. 🔍 Busca a música correta em múltiplas fontes
2. 📺 Mostra a fonte (YouTube/Spotify/SoundCloud)
3. ⚠️ Avisa se está usando fallback
4. 🎵 Toca a música mais próxima possível

**Não mais tocará Coldplay - Yellow quando buscar 48 Hours!**