# PROMPT PARA CRIAR ANALISADOR DE RELATÓRIOS BITDEFENDER

Crie um sistema completo de análise de relatórios BitDefender e KACE com interface gráfica Tkinter.

## ESTRUTURA DE PASTAS
```
Analisador/
├── analisador.py (arquivo principal)
├── config.txt (configurações)
├── icon.ico (ícone opcional)
├── config/
│   ├── maquinas_so_kace.json (mapeamento máquinas → SO)
│   ├── endpoints_so.json (mapeamento endpoints → SO)
│   ├── filtros_kace.json (filtros gerais)
│   └── endpoints_excluir.json (lista exclusão)
├── scripts/
│   ├── excel_helper.py
│   ├── rotina/
│   │   ├── 02_analise_de_aplicativos_bloqueados.py
│   │   ├── 03_analise_de_atualizacao_do_antivirus.py
│   │   ├── 04_analise_de_modulos_do_endpoint.py
│   │   ├── 05_analise_de_sites_bloqueados.py
│   │   ├── 06_analise_de_antiphishing.py
│   │   ├── 07_analise_de_scans_dos_endpoints.py
│   │   ├── 08_maquinas_sem_bitdefender.py
│   │   └── 09_endpoints_sem_kace.py
│   └── gerais/
│       ├── 10_extrair_so_kace.py
│       └── 13_extrair_endpoints_so.py
└── relatorios_gerados/ (criado automaticamente)
```

## ARQUIVO PRINCIPAL: analisador.py

### Funcionalidades Core:
1. **Interface Tkinter**:
   - Janela 1000x700 centralizada, redimensionável (mínimo 800x600)
   - Notebook com 2 abas: "🔄 Rotina" e "📊 Gerais"
   - Seleção de 1 ou 2 arquivos CSV (detecção automática)
   - Botão "Analisar" (habilitado apenas quando arquivos válidos)
   - Área de resultados (ScrolledText)
   - Lista de arquivos gerados (últimos 10, duplo clique abre)

2. **Sistema de Plugins**:
   - Carrega scripts dinamicamente de `scripts/rotina/` e `scripts/gerais/`
   - Cada script deve ter: `NOME_ANALISE` e função `analisar(df)` ou `analisar(df1, df2)`
   - Ordena por numeração do arquivo (ex: 02_, 03_)

3. **Configurações** (config.txt):
   - largura, altura, pasta_scripts, pasta_relatorios, max_arquivos, min_tentativas_urls

4. **Janela de Configurações** (⚙️):
   - Aba "Configurações": editar config.txt
   - Aba "Filtros": configurar filtros_kace.json e endpoints_excluir.json
   - Listbox com scripts disponíveis

5. **Leitura de CSV**:
   - Tenta encodings: utf-8-sig, utf-8, latin1, cp1252
   - Remove colunas completamente vazias
   - Tratamento de erros robusto

## HELPER: scripts/excel_helper.py

```python
import pandas as pd
import os

def salvar_multiplas_abas(dados_abas, nome_arquivo, pasta_destino):
    """
    Salva múltiplos DataFrames em Excel com abas.
    dados_abas: dict {'nome_aba': dataframe}
    """
    nome_limpo = "".join(c for c in nome_arquivo if c.isalnum() or c in (' ', '-', '_')).rstrip() or "arquivo"
    os.makedirs(pasta_destino, exist_ok=True)
    arquivo_final = os.path.join(pasta_destino, f"{nome_limpo}.xlsx")
    
    with pd.ExcelWriter(arquivo_final, engine='openpyxl') as writer:
        for nome_aba, df in dados_abas.items():
            df.to_excel(writer, sheet_name=nome_aba[:31], index=False)
    
    return arquivo_final
```

## SCRIPTS DE EXTRAÇÃO

### 10_extrair_so_kace.py
- Lê CSV do KACE
- Extrai "Nome do sistema" + "Nome de SO"
- Salva 5 variações de cada nome em `config/maquinas_so_kace.json`:
  1. Nome original
  2. Nome maiúscula
  3. Nome sem domínio
  4. Nome sem domínio maiúscula
  5. Nome normalizado (função limpar_nome)

### 13_extrair_endpoints_so.py
- Lê CSV do BitDefender
- Extrai "Nome do Endpoint" + "Tipo de sistema operacional"
- Salva 5 variações em `config/endpoints_so.json`

**Função limpar_nome() (usar em ambos)**:
```python
def limpar_nome(nome):
    if pd.isna(nome) or nome == '':
        return ''
    nome = str(nome).upper().strip()
    sufixos = ['.LOCAL.INATEL.BR', '.INATEL.BR', '.LOCAL', '.CORP', '.DOMAIN']
    for sufixo in sufixos:
        if nome.endswith(sufixo):
            nome = nome[:-len(sufixo)]
    return nome.strip()
```

## SCRIPTS DE ANÁLISE PRINCIPAIS

### 07_analise_de_scans_dos_endpoints.py
- Mapeamento flexível de colunas (busca variações)
- Gera 2 abas: "Todos os Dados" e "Análise Completa"
- Colunas: Nome do Endpoint, FQDN, Nome da Análise, Tipo de Análise, Recorrência, Análises bem sucedidas, Falhas em análises, Última verificação

### 04_analise_de_modulos_do_endpoint.py
- Dialog pergunta: Desktop ou Servidor
- Desktop: remove coluna "Controle de Dispositivos"
- Servidor: mantém todas colunas
- Identifica módulos desabilitados e não instalados

### 08_maquinas_sem_bitdefender.py
- Recebe 2 arquivos (KACE + BitDefender)
- Detecção automática de qual é qual
- Remove BWX do KACE
- Filtra máquinas ativas (último inventário < 7 dias)
- Busca SO usando `maquinas_so_kace.json`
- Gera Excel com coluna "Sistema Operacional"

### 09_endpoints_sem_kace.py
- Recebe 2 arquivos (KACE + BitDefender)
- Remove endpoints com "SRV"
- Remove endpoints da lista de exclusão
- Filtra endpoints ativos (última visualização < 7 dias)
- Busca SO usando `endpoints_so.json`
- Gera Excel com coluna "Sistema Operacional"

## FUNÇÃO DE BUSCA DE SO (usar em 08 e 09)

```python
def buscar_so(nome_original, mapeamento_json):
    # Estratégia 1: Nome exato
    if nome_original in mapeamento_json:
        return mapeamento_json[nome_original]
    
    # Estratégia 2: Nome maiúscula
    nome_upper = nome_original.upper()
    if nome_upper in mapeamento_json:
        return mapeamento_json[nome_upper]
    
    # Estratégia 3: Nome sem domínio
    nome_sem_dominio = nome_original.split('.')[0].upper()
    if nome_sem_dominio in mapeamento_json:
        return mapeamento_json[nome_sem_dominio]
    
    # Estratégia 4: Busca case-insensitive
    for key in mapeamento_json.keys():
        if key.upper() == nome_upper or key.upper() == nome_sem_dominio:
            return mapeamento_json[key]
    
    # Estratégia 5: Nome normalizado
    nome_limpo = limpar_nome(nome_original)
    for key in mapeamento_json.keys():
        if limpar_nome(key) == nome_limpo:
            return mapeamento_json[key]
    
    return 'N/A'
```

## OTIMIZAÇÕES IMPLEMENTADAS

1. **Código removido**:
   - Configuração de tema (não usado)
   - Fallback para classificação automática de scripts
   - Código duplicado de validação

2. **Mapeamento de SO melhorado**:
   - Scripts de extração salvam múltiplas variações
   - Busca em 5 estratégias diferentes
   - Garante que SO seja encontrado independente da variação

3. **Interface simplificada**:
   - Apenas configurações essenciais
   - Filtros em interface dedicada
   - Validação robusta de arquivos

## CONTRATO DOS PLUGINS

Todos os scripts devem seguir:
```python
# --- CONTRATO DO PLUGIN (OBRIGATÓRIO) ---
NOME_ANALISE = "Nome da Análise"
# -----------------------------------------

import pandas as pd
from datetime import datetime
import os

def analisar(df):  # ou analisar(df1, df2) para 2 arquivos
    """Descrição da análise"""
    try:
        # Lógica da análise
        # ...
        
        # Gera Excel
        import sys
        sys.path.append('scripts')
        from excel_helper import salvar_multiplas_abas
        
        dados_abas = {'Aba1': df_resultado}
        arquivo = salvar_multiplas_abas(dados_abas, f"nome_{timestamp}", "relatorios_gerados/pasta")
        
        # Retorna string formatada
        return "✅ RESULTADO\n" + resultado_texto
        
    except Exception as e:
        return f"❌ ERRO: {str(e)}"
```

## DEPENDÊNCIAS

```
pandas
openpyxl
tkinter (built-in)
```

## EXECUÇÃO

```python
if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()
```

---

**IMPORTANTE**: 
- Use apenas código essencial, sem comentários excessivos
- Tratamento de erros em todas operações de arquivo
- Interface responsiva e intuitiva
- Mapeamento de SO robusto com múltiplas estratégias
