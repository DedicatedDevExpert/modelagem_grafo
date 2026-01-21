# Modelagem e Reestruturação de um Sistema de Recomendação Musical com Neo4j

Este documento descreve **todos os comandos Cypher utilizados** para importar dados a partir de arquivos CSV, remodelar os dados em forma de grafo e implementar um **sistema de recomendação musical baseado em grafos**, conforme o desafio proposto.

---

## 1. Definição do Modelo de Grafo

### Nós (Labels)
- `Usuario`
- `Musica`
- `Artista`
- `Genero`
- `Tag`

### Relacionamentos
- `(:Artista)-[:CANTA]->(:Musica)`
- `(:Musica)-[:PERTENCE_A]->(:Genero)`
- `(:Musica)-[:TEM_TAG]->(:Tag)`
- `(:Usuario)-[:CURTIU]->(:Musica)`
- `(:Usuario)-[:ESCUTOU]->(:Musica)`

---

## 2. Criação de Constraints (Unicidade)

```cypher
CREATE CONSTRAINT artista_nome IF NOT EXISTS
FOR (a:Artista)
REQUIRE a.nome IS UNIQUE;

CREATE CONSTRAINT genero_nome IF NOT EXISTS
FOR (g:Genero)
REQUIRE g.nome IS UNIQUE;

CREATE CONSTRAINT tag_nome IF NOT EXISTS
FOR (t:Tag)
REQUIRE t.nome IS UNIQUE;

CREATE CONSTRAINT usuario_nome IF NOT EXISTS
FOR (u:Usuario)
REQUIRE u.nome IS UNIQUE;
```

---

## 3. Importação de Músicas via CSV

```cypher
LOAD CSV WITH HEADERS FROM 'file:///musicas.csv' AS row
MERGE (m:Musica {
  id: row.id,
  name: row.name,
  artist: row.artist,
  genre: row.genre,
  tags: row.tags,
  spotify_preview_url: row.spotify_preview_url
});
```

---

## 4. Remodelagem: Artistas como Nós

```cypher
MATCH (m:Musica)
WITH DISTINCT m.artist AS nome
WHERE nome IS NOT NULL AND trim(nome) <> ""
MERGE (:Artista {nome: nome});
```

### Relação `CANTA`

```cypher
MATCH (m:Musica)
MATCH (a:Artista {nome: m.artist})
MERGE (a)-[:CANTA]->(m);
```

---

## 5. Remodelagem de Gêneros

```cypher
MATCH (m:Musica)
WITH DISTINCT m.genre AS nome
WHERE nome IS NOT NULL AND trim(nome) <> ""
MERGE (:Genero {nome: nome});
```

```cypher
MATCH (m:Musica)
MATCH (g:Genero {nome: m.genre})
MERGE (m)-[:PERTENCE_A]->(g);
```

---

## 6. Normalização de Tags

```cypher
MATCH (m:Musica)
WHERE m.tags IS NOT NULL
UNWIND split(m.tags, ",") AS tag
WITH trim(tag) AS nome
WHERE nome <> ""
MERGE (:Tag {nome: nome});
```

```cypher
MATCH (m:Musica)
WHERE m.tags IS NOT NULL
UNWIND split(m.tags, ",") AS tag
WITH m, trim(tag) AS nome
WHERE nome <> ""
MATCH (t:Tag {nome: nome})
MERGE (m)-[:TEM_TAG]->(t);
```

---

## 7. Criação de Usuários

```cypher
UNWIND [
  "Ana Silva",
  "Bruno Costa",
  "Carlos Mendes",
  "Daniela Rocha",
  "Eduardo Lima",
  "Fernanda Alves",
  "Gustavo Pereira",
  "Juliana Santos",
  "Lucas Oliveira",
  "Mariana Ribeiro"
] AS nome
MERGE (:Usuario {nome: nome});
```

---

## 8. Interações dos Usuários

### CURTIU

```cypher
MATCH (u:Usuario), (m:Musica)
WITH u, m
ORDER BY rand()
LIMIT 400
MERGE (u)-[:CURTIU]->(m);
```

### ESCUTOU (com propriedades)

```cypher
MATCH (u:Usuario {nome: "Ana Silva"})
MATCH (m:Musica {name: "Creep", artist: "Radiohead"})
MERGE (u)-[e:ESCUTOU]->(m)
ON CREATE SET
  e.vezes = 1,
  e.primeira_vez = datetime(),
  e.ultima_vez = datetime()
ON MATCH SET
  e.vezes = e.vezes + 1,
  e.ultima_vez = datetime();
```

---

## 9. Consultas de Recomendação

### Usuários com gosto similar

```cypher
MATCH (ana:Usuario {nome: "Ana Silva"})-[e1:ESCUTOU]->(m:Musica)
MATCH (outro:Usuario)-[e2:ESCUTOU]->(m)
WHERE outro <> ana
RETURN outro.nome AS usuario_semelhante,
       count(m) AS musicas_em_comum,
       sum(e2.vezes) AS intensidade
ORDER BY musicas_em_comum DESC, intensidade DESC
LIMIT 5;
```

### Recomendar músicas não escutadas

```cypher
MATCH (ana:Usuario {nome: "Ana Silva"})-[e1:ESCUTOU]->(m:Musica)
MATCH (outro:Usuario)-[e2:ESCUTOU]->(m)
WHERE outro <> ana
MATCH (outro)-[e3:ESCUTOU]->(rec:Musica)
WHERE NOT (ana)-[:ESCUTOU]->(rec)
RETURN rec.name AS musica,
       rec.artist AS artista,
       sum(e3.vezes) AS relevancia
ORDER BY relevancia DESC
LIMIT 10;
```

### Recomendar novos artistas

```cypher
MATCH (ana:Usuario {nome: "Ana Silva"})-[:ESCUTOU]->(:Musica)<-[:CANTA]-(a:Artista)
WITH collect(DISTINCT a) AS artistas_atuais
MATCH (outro:Usuario)-[:ESCUTOU]->(:Musica)<-[:CANTA]-(novo:Artista)
WHERE NOT novo IN artistas_atuais
RETURN novo.nome AS artista_recomendado,
       count(*) AS relevancia
ORDER BY relevancia DESC
LIMIT 10;
```

---

## 10. Desafios Enfrentados no Projeto

Durante o desenvolvimento do sistema de recomendação baseado em grafos, diversos desafios técnicos e conceituais foram enfrentados, comuns em projetos reais de engenharia de dados e software:

- **Transição do modelo relacional para grafo**: inicialmente, os dados estavam estruturados de forma tabular (CSV), exigindo uma mudança de mentalidade para representar entidades e relacionamentos de forma explícita.
- **Normalização de atributos**: campos como `artist`, `genre` e `tags`, que originalmente eram apenas textos, precisaram ser transformados em nós independentes para permitir consultas complexas e recomendações eficientes.
- **Controle de duplicidade**: a criação correta de constraints foi essencial para evitar nós duplicados durante múltiplas execuções de scripts de importação.
- **Modelagem de interações**: decidir quais comportamentos seriam relacionamentos simples (`CURTIU`) e quais deveriam conter propriedades (`ESCUTOU`) foi um ponto crítico do projeto.
- **Performance e escalabilidade**: mesmo em um ambiente de testes, foi necessário pensar em como as consultas se comportariam com grandes volumes de dados.

---

## 11. Aprendizados Técnicos e Conceituais

Ao longo do projeto, foram consolidados diversos aprendizados relevantes para a formação de um desenvolvedor em nível de engenharia:

- **Pensamento orientado a grafos**: compreender que o valor do Neo4j está nas conexões e não apenas nos dados isolados.
- **Importância das constraints**: garantir unicidade é fundamental para a integridade do grafo.
- **Relacionamentos como primeira classe**: no Neo4j, relacionamentos podem (e devem) conter informações importantes, como contadores e timestamps.
- **Cypher como linguagem declarativa**: aprendizado prático de como escrever consultas legíveis, performáticas e expressivas.
- **Modelagem evolutiva**: o grafo foi sendo refinado à medida que novos requisitos surgiam, simulando um cenário real de projeto.

---

## 12. Boas Práticas Aplicadas

Durante o desenvolvimento, foram seguidas boas práticas comuns em projetos profissionais:

- Uso de `MERGE` em vez de `CREATE` para evitar duplicações.
- Separação clara entre **importação**, **modelagem** e **consultas**.
- Nomenclatura consistente para labels, relacionamentos e propriedades.
- Criação de dados sintéticos para simular comportamento real de usuários.
- Escrita de consultas reutilizáveis e fáceis de manter.

---

## 13. Possíveis Evoluções do Projeto

Como todo projeto de engenharia, este sistema pode evoluir em diversas direções:

- Inclusão de pesos temporais para dar mais relevância a escutas recentes.
- Criação de relacionamentos adicionais como `SEGUIU` (usuário → artista).
- Integração com algoritmos de Graph Data Science.
- Adoção de pipelines automatizados de ingestão de dados.
- Implementação de testes de performance e otimização de consultas.

---

## Conclusão

O sistema foi totalmente remodelado para uma abordagem **orientada a grafos**, onde entidades são representadas como nós e comportamentos como relacionamentos. Além de atender aos requisitos funcionais do desafio proposto, o projeto proporcionou uma experiência prática próxima da realidade de um **projeto de engenharia de software e dados**, consolidando conhecimentos técnicos, boas práticas e visão arquitetural.

