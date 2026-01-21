# 🔧 Guia Completo de Comandos para Teste e Diagnóstico

## 📋 Índice
1. [Comandos de Teste de Conexão](#comandos-de-teste-de-conexão)
2. [Comandos de Diagnóstico de Rede](#comandos-de-diagnóstico-de-rede)
3. [Scripts Python de Teste](#scripts-python-de-teste)
4. [Comandos para Iniciar/Parar Serviços](#comandos-para-iniciarparar-serviços)
5. [Páginas HTML de Teste](#páginas-html-de-teste)
6. [Comandos de Verificação de Arquivos](#comandos-de-verificação-de-arquivos)

---

## 🌐 Comandos de Teste de Conexão

### 1. **Testar Conexão com Neo4j (Python)**
```bash
# Navegar para o diretório do projeto
cd "c:\Users\marco\OneDrive\Desktop\desafio n4j\sistemaN4J"

# Executar teste de conexão
python test_connection.py
```
**O que faz:** Testa se o banco Neo4j está respondendo
**Resultado esperado:** "Conectado com sucesso"

### 2. **Verificar se API está rodando na porta 8000**
```bash
# Verificar portas em uso
netstat -an | findstr :8000
```
**O que faz:** Mostra se algum processo está usando a porta 8000
**Resultado esperado:** 
```
TCP    127.0.0.1:8000         0.0.0.0:0              LISTENING
```

### 3. **Testar Endpoints da API**
```bash
# Navegar para o diretório
cd "c:\Users\marco\OneDrive\Desktop\desafio n4j\sistemaN4J"

# Executar teste dos endpoints
python testar_api_endpoints.py
```
**O que faz:** Testa todos os endpoints principais da API
**Resultado esperado:** Status 200 para todos os endpoints

---

## 🔍 Comandos de Diagnóstico de Rede

### 4. **Verificar Conectividade Local**
```bash
# Testar se localhost responde
ping 127.0.0.1

# Testar porta específica (requer telnet)
telnet 127.0.0.1 8000
```
**O que faz:** Verifica conectividade básica de rede
**Nota:** Se telnet não estiver instalado, use `curl` ou `wget`

### 5. **Testar com cURL (se disponível)**
```bash
# Testar endpoint health
curl http://127.0.0.1:8000/health

# Testar endpoint de busca
curl "http://127.0.0.1:8000/buscar?q=imagine"

# Testar endpoint de recomendações
curl http://127.0.0.1:8000/recomendar/123
```
**O que faz:** Testa endpoints diretamente via linha de comando
**Resultado esperado:** Resposta JSON dos endpoints

---

## 🐍 Scripts Python de Teste

### 6. **Script de Teste de Conexão Neo4j**
**Arquivo:** `test_connection.py`
```python
from neo4j import GraphDatabase

URI = "neo4j+s://1ad7b1dc.databases.neo4j.io"
USER = "neo4j"
PASSWORD = "DJyRr34Hd2qs_sVHMPAnRwGbt-HhE1t5sZhNQSwOLA4"

driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

with driver.session() as session:
    result = session.run("RETURN 'Conectado com sucesso' AS msg")
    print(result.single()["msg"])

driver.close()
```
**Como usar:**
```bash
python test_connection.py
```

### 7. **Script de Teste de Endpoints**
**Arquivo:** `testar_api_endpoints.py`
```python
import requests
import json

API_URL = "http://127.0.0.1:8000"

def testar_endpoint(endpoint, descricao):
    try:
        response = requests.get(f"{API_URL}{endpoint}", timeout=5)
        print(f"OK {descricao}: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Resposta: {json.dumps(data, indent=2)[:200]}...")
        return True
    except requests.exceptions.ConnectionError:
        print(f"ERRO {descricao}: Conexao recusada")
        return False
    except Exception as e:
        print(f"ERRO {descricao}: {str(e)}")
        return False

# Testar endpoints
testar_endpoint("/health", "Health Check")
testar_endpoint("/recomendar/123", "Recomendacoes")
testar_endpoint("/buscar?q=imagine", "Busca de Musica")
```
**Como usar:**
```bash
python testar_api_endpoints.py
```

---

## 🚀 Comandos para Iniciar/Parar Serviços

### 8. **Iniciar API FastAPI**
```bash
# Método 1: Uvicorn direto
cd "c:\Users\marco\OneDrive\Desktop\desafio n4j\sistemaN4J"
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload

# Método 2: Python direto (se configurado)
python main.py

# Método 3: Com logs detalhados
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload --log-level debug
```
**O que faz:** Inicia o servidor da API
**Resultado esperado:** 
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

### 9. **Parar Processos na Porta 8000**
```bash
# Encontrar processo usando a porta
netstat -ano | findstr :8000

# Matar processo (substitua PID pelo número encontrado)
taskkill /PID [NUMERO_DO_PID] /F

# Exemplo:
taskkill /PID 1234 /F
```
**O que faz:** Para processos que estão usando a porta 8000

---

## 🌐 Páginas HTML de Teste

### 10. **Página de Teste Simples**
**Arquivo:** `teste-api.html`
```html
<!DOCTYPE html>
<html>
<head><title>Teste API</title></head>
<body>
    <h1>Teste de Conexão API</h1>
    <button onclick="testarConexao()">Testar API</button>
    <div id="resultado"></div>

    <script>
        const API = "http://127.0.0.1:8000";
        
        async function testarConexao() {
            const resultado = document.getElementById('resultado');
            resultado.innerHTML = 'Testando...';
            
            try {
                const response = await fetch(API + '/health');
                const data = await response.json();
                resultado.innerHTML = `✅ Sucesso: ${JSON.stringify(data)}`;
            } catch (error) {
                resultado.innerHTML = `❌ Erro: ${error.message}`;
            }
        }
    </script>
</body>
</html>
```
**Como usar:**
```bash
# Abrir no navegador
start "" "c:\Users\marco\OneDrive\Desktop\desafio n4j\sistemaN4J\teste-api.html"
```

---

## 📁 Comandos de Verificação de Arquivos

### 11. **Listar Arquivos do Projeto**
```bash
# Listar todos os arquivos
dir "c:\Users\marco\OneDrive\Desktop\desafio n4j\sistemaN4J"

# Listar apenas arquivos Python
dir "c:\Users\marco\OneDrive\Desktop\desafio n4j\sistemaN4J\*.py"

# Verificar se arquivo específico existe
if exist "c:\Users\marco\OneDrive\Desktop\desafio n4j\sistemaN4J\main.py" echo "Arquivo existe" else echo "Arquivo não encontrado"
```

### 12. **Verificar Conteúdo de Arquivos**
```bash
# Mostrar primeiras linhas do arquivo
type "c:\Users\marco\OneDrive\Desktop\desafio n4j\sistemaN4J\main.py" | more

# Buscar texto específico em arquivo
findstr "FastAPI" "c:\Users\marco\OneDrive\Desktop\desafio n4j\sistemaN4J\main.py"
```

---

## 🔧 Comandos de Diagnóstico Avançado

### 13. **Verificar Instalação de Dependências**
```bash
# Verificar se FastAPI está instalado
python -c "import fastapi; print('FastAPI instalado')"

# Verificar se Neo4j driver está instalado
python -c "import neo4j; print('Neo4j driver instalado')"

# Verificar se requests está instalado
python -c "import requests; print('Requests instalado')"

# Instalar dependências se necessário
pip install fastapi uvicorn neo4j requests
```

### 14. **Verificar Versões**
```bash
# Versão do Python
python --version

# Versão do pip
pip --version

# Listar pacotes instalados
pip list

# Verificar pacotes específicos
pip show fastapi
pip show neo4j
```

---

## 🚨 Comandos de Solução de Problemas

### 15. **Limpar Cache e Reinstalar**
```bash
# Limpar cache do pip
pip cache purge

# Reinstalar dependências
pip uninstall fastapi uvicorn neo4j requests -y
pip install fastapi uvicorn neo4j requests

# Reinstalar de requirements.txt
pip install -r requirements.txt
```

### 16. **Verificar Firewall e Antivírus**
```bash
# Verificar regras do firewall (como administrador)
netsh advfirewall firewall show rule name=all | findstr 8000

# Adicionar regra do firewall (como administrador)
netsh advfirewall firewall add rule name="API Port 8000" dir=in action=allow protocol=TCP localport=8000
```

---

## 📝 Sequência Recomendada de Testes

### **Passo 1: Verificar Ambiente**
```bash
cd "c:\Users\marco\OneDrive\Desktop\desafio n4j\sistemaN4J"
python --version
pip list | findstr fastapi
```

### **Passo 2: Testar Neo4j**
```bash
python test_connection.py
```

### **Passo 3: Verificar Porta**
```bash
netstat -an | findstr :8000
```

### **Passo 4: Iniciar API**
```bash
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

### **Passo 5: Testar Endpoints**
```bash
# Em outro terminal
python testar_api_endpoints.py
```

### **Passo 6: Testar Frontend**
```bash
start "" "teste-api.html"
```

---

## 🎯 Interpretação de Resultados

### **✅ Sucesso:**
- Neo4j: "Conectado com sucesso"
- API: Status 200 em todos endpoints
- Frontend: "API Online" aparece na tela

### **❌ Problemas Comuns:**
- **"Conexão recusada"**: API não está rodando
- **"Timeout"**: Firewall bloqueando
- **"CORS error"**: Problema de configuração
- **"Module not found"**: Dependência não instalada

### **🔧 Soluções:**
1. **API não roda**: Verificar dependências e porta
2. **Neo4j falha**: Verificar credenciais e internet
3. **Frontend não conecta**: Verificar CORS e URL da API
4. **Porta ocupada**: Matar processo ou usar outra porta

---

## 📚 Comandos Extras para Aprendizado

### **Monitoramento em Tempo Real**
```bash
# Monitorar logs da API
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload --log-level debug

# Monitorar conexões de rede
netstat -an | findstr :8000

# Monitorar processos
tasklist | findstr python
```

### **Backup e Restauração**
```bash
# Fazer backup do projeto
xcopy "c:\Users\marco\OneDrive\Desktop\desafio n4j\sistemaN4J" "c:\backup\sistemaN4J" /E /I

# Criar arquivo de dependências
pip freeze > requirements.txt
```

---

## 🎓 Dicas para Iniciantes

1. **Sempre execute comandos no diretório correto**
2. **Leia as mensagens de erro completamente**
3. **Teste um componente por vez**
4. **Mantenha logs dos testes realizados**
5. **Use Ctrl+C para parar processos em execução**
6. **Verifique se tem permissões de administrador quando necessário**

---

## 📞 Comandos de Emergência

```bash
# Parar todos os processos Python
taskkill /IM python.exe /F

# Reiniciar serviço de rede (como administrador)
ipconfig /flushdns

# Verificar se há conflitos de porta
netstat -ano | findstr LISTENING
```

**⚠️ Use comandos de emergência apenas quando necessário!**