# 🛡️ BitDefender Report Analyzer

Ferramenta desktop desenvolvida em Python para análise de relatórios exportados do BitDefender GravityZone. Permite identificar módulos desabilitados, endpoints desatualizados, máquinas sem proteção, sites bloqueados e muito mais — tudo com geração automática de relatórios em Excel.

---

## 📁 Estrutura do Projeto

```
Analisador - Suehtam/
│
├── analisador.py                  # Ponto de entrada — interface gráfica principal (Tkinter)
├── requirements.txt               # Dependências Python do projeto
├── config.txt                     # Configurações editáveis pelo usuário
├── Analisador.bat                 # Atalho para executar o programa no Windows
├── icon.ico                       # Ícone da aplicação
│
├── config/                        # Arquivos de configuração e persistência
│   ├── config.py                  # Constantes e configurações avançadas do sistema
│   ├── endpoints_excluir.json     # Lista de endpoints ignorados na análise "Endpoints sem KACE"
│   ├── endpoints_so.json          # Mapeamento endpoint → Sistema Operacional (BitDefender)
│   ├── filtros_kace.json          # Filtros de exclusão aplicados ao KACE e BitDefender
│   ├── maquinas_so_kace.json      # Mapeamento máquina → Sistema Operacional (KACE)
│   ├── observacoes_antiphishing.json  # Observações salvas para URLs de phishing
│   ├── observacoes_apps.json      # Observações salvas para aplicativos bloqueados
│   ├── observacoes_urls.json      # Observações salvas para sites bloqueados
│   └── versoes_bitdefender.json   # Versões atuais do BitDefender por SO
│
├── scripts/                       # Módulos auxiliares e scripts de análise
│   ├── config_helper.py           # Lê configurações do config.txt para uso nos scripts
│   ├── excel_helper.py            # Gera arquivos Excel com múltiplas abas (openpyxl)
│   ├── filtros_helper.py          # Aplica filtros de colunas configurados pelo usuário
│   ├── column_detector.py         # Detecta colunas automaticamente nos CSVs
│   ├── logger.py                  # Sistema de logging com códigos de erro categorizados
│   │
│   ├── rotina/                    # Scripts de análise executados periodicamente
│   │   ├── 02_analise_de_aplicativos_bloqueados.py
│   │   ├── 03_analise_de_atualizacao_do_antivirus.py
│   │   ├── 04_analise_de_modulos_do_endpoint.py
│   │   ├── 05_analise_de_sites_bloqueados.py
│   │   ├── 06_analise_de_antiphishing.py
│   │   ├── 07_analise_de_scans_dos_endpoints.py
│   │   ├── 08_maquinas_sem_bitdefender.py
│   │   └── 09_endpoints_sem_kace.py
│   │
│   └── gerais/                    # Scripts de uso geral / utilitários
│       ├── 01_conversao_csv_xlsx.py
│       ├── 10_analise_de_maquinas_no_kace_com_filtro.py
│       ├── 10_extrair_so_kace.py
│       ├── 11_analise_de_maquinas_no_bitdefender_com_filtro.py
│       ├── 12_analise_enderecos_mac_duplicados.py
│       └── 13_extrair_endpoints_so.py
│
├── relatorios_gerados/            # Saída dos relatórios Excel gerados
│   ├── antiphishing_observacoes/
│   ├── apps_observacoes/
│   ├── endpoints_desatualizados/
│   ├── endpoints_sem_kace/
│   ├── modulos_desabilitados/
│   ├── scan_endpoints/
│   ├── secoes_separadas/
│   └── urls_observacoes/
│
├── logs/                          # Logs de execução (gerado automaticamente)
│   └── analisador.log
│
└── temp/                          # Arquivos temporários (gerado automaticamente)
```

---

## ⚙️ Requisitos

- Python 3.10 ou superior
- Dependências listadas em `requirements.txt`:

```
pandas>=2.0.0
openpyxl>=3.1.0
```

Para instalar, execute:

```
dependencias.bat
```

---

## 🚀 Como Executar

Execute o arquivo `Analisador.bat` ou rode diretamente:

```bash
python analisador.py
```

---

## 🔌 Contrato de Plugin (Scripts de Análise)

Todo script de análise deve seguir o contrato abaixo para ser carregado automaticamente pela interface:

```python
# Obrigatório: nome exibido na interface
NOME_ANALISE = "Nome da Análise"

# Obrigatório: função principal que recebe o DataFrame e retorna string com resultado
def analisar(df):
    ...
    return "resultado como string"
```

Scripts que precisam de dois arquivos CSV devem aceitar `analisar(df_primeiro, df_segundo=None)`.

---

## 📊 Scripts de Análise — Rotina

| Arquivo | Nome na Interface | Descrição |
|---|---|---|
| `02_analise_de_aplicativos_bloqueados.py` | Análise de Aplicativos Bloqueados | Lista apps bloqueados e permite adicionar observações e nível de risco |
| `03_analise_de_atualizacao_do_antivirus.py` | Análise de Atualização do Antivírus | Identifica endpoints com versão desatualizada do BitDefender |
| `04_analise_de_modulos_do_endpoint.py` | Análise de Módulos do Endpoint | Detecta módulos de segurança desabilitados ou ausentes |
| `05_analise_de_sites_bloqueados.py` | Análise de Sites Bloqueados | Separa seções do relatório e permite adicionar observações às URLs |
| `06_analise_de_antiphishing.py` | Análise de Antiphishing | Processa detecções de phishing com separação de seções e observações |
| `07_analise_de_scans_dos_endpoints.py` | Análise de Scans dos Endpoints | Filtra e organiza dados de scans por tipo de análise |
| `08_maquinas_sem_bitdefender.py` | Máquinas sem BitDefender | Compara KACE × BitDefender e identifica máquinas sem proteção |
| `09_endpoints_sem_kace.py` | Endpoints sem KACE | Compara BitDefender × KACE e identifica endpoints não gerenciados |

---

## 🛠️ Módulos Auxiliares

### `scripts/logger.py`
Sistema de logging centralizado. Registra erros com código, categoria e solução orientada ao usuário. Grava em `logs/analisador.log` e exibe no console.

**Uso:**
```python
from scripts.logger import registrar_erro, registrar_info

registrar_info("Análise iniciada")
registrar_erro("E001", detalhe="pandas não encontrado", exc=e)
```

**Catálogo de Erros:**

| Código | Título | Categoria | Solução |
|---|---|---|---|
| E001 | Dependências ausentes | Ambiente | Execute `dependencias.bat` |
| E002 | Arquivo CSV não encontrado | Arquivo | Verifique o caminho do arquivo |
| E003 | Arquivo CSV vazio ou inválido | Arquivo | Verifique o formato do CSV |
| E004 | Problema de codificação | Arquivo | Salve como UTF-8 |
| E005 | Coluna obrigatória não encontrada | Dados | Verifique o relatório exportado |
| E006 | Erro ao salvar Excel | Arquivo | Feche o arquivo e verifique permissões |
| E007 | Erro ao carregar script | Script | Verifique a sintaxe do script |
| E008 | Erro ao carregar config.txt | Configuração | Verifique o formato do arquivo |
| E009 | Erro ao carregar JSON | Configuração | Verifique os arquivos em `config/` |
| E010 | Erro inesperado | Sistema | Consulte `logs/analisador.log` |

---

### `scripts/excel_helper.py`
Gera arquivos `.xlsx` com múltiplas abas usando `openpyxl`. Possui fallback para `.csv` caso a biblioteca não esteja disponível.

### `scripts/config_helper.py`
Lê o arquivo `config.txt` e retorna as configurações como dicionário. Usado pelos scripts de análise para obter parâmetros como `min_tentativas_urls`.

### `scripts/filtros_helper.py`
Carrega e aplica filtros de colunas configurados pelo usuário via interface gráfica. Os filtros são persistidos em `config/filtros_colunas.json`.

---

## 🗂️ Arquivos de Configuração

| Arquivo | Descrição |
|---|---|
| `config.txt` | Configurações gerais: tamanho da janela, pastas, tema, mínimo de tentativas de URLs |
| `config/versoes_bitdefender.json` | Versões atuais do BitDefender para Windows, Linux e macOS |
| `config/filtros_kace.json` | Termos que excluem máquinas da análise (ex: `BWX`, `SRV`) |
| `config/endpoints_excluir.json` | Endpoints específicos ignorados na análise "Endpoints sem KACE" |
| `config/endpoints_so.json` | Mapeamento de endpoints para Sistema Operacional (BitDefender) |
| `config/maquinas_so_kace.json` | Mapeamento de máquinas para Sistema Operacional (KACE) |
| `config/observacoes_*.json` | Observações salvas pelo usuário para reutilização futura |

---

## 📝 Logs

Os logs são salvos automaticamente em `logs/analisador.log` com rotação de arquivo (máx. 5MB, 3 backups).

Níveis utilizados:
- `INFO` — operações normais
- `WARNING` — situações inesperadas não críticas
- `ERROR` — erros com código catalogado e solução

---

## 👤 Informações

- **Criador:** Matheus Guerzoni
- **Versão:** 1.0 Oficial
- **Setor:** CTIC / SSI — Suehtam
