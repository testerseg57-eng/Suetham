# 📋 CHANGELOG — BitDefender Report Analyzer

Registro de todas as mudanças, correções e melhorias aplicadas ao projeto.

---

## [Não lançado]

### Adicionado
- `scripts/logger.py` — Sistema de logging centralizado com catálogo de erros (E001–E010), exibição no console e gravação em `logs/analisador.log` com rotação de arquivo.
- `README.md` — Documentação completa da estrutura do projeto, scripts, módulos auxiliares, arquivos de configuração e catálogo de erros.
- `CHANGELOG.md` — Este arquivo. Registra todas as mudanças e soluções aplicadas.
- `analisador.py` — Integrado o logger nos 4 pontos críticos da aplicação:
  - `carregar_configuracoes`: erros E008 e E010
  - `salvar_configuracoes`: erros E006 e E010
  - `carregar_scripts_analise`: erro E007 (rotina, gerais e fallback)
  - `run_analysis`: erros E002, E003, E004 e E010
  - Inicialização e encerramento da aplicação registrados com `registrar_info`

---

## [2025] — Correções e Melhorias

### Corrigido

### Melhorado

#### Contador de progresso nas janelas de observação
- **Arquivos:** `scripts/rotina/02_analise_de_aplicativos_bloqueados.py`, `05_analise_de_sites_bloqueados.py`, `06_analise_de_antiphishing.py`
- **Melhoria:** Adicionado contador de progresso no título das janelas de observação no formato `(1/5)`. O total considera apenas os itens que realmente abrirão janela (sem observação salva). O resultado final exibe a linha `Novas observações inseridas: X de Y`.

---

#### Coluna de contagem de módulos faltantes nas abas do Excel
- **Arquivo:** `scripts/rotina/04_analise_de_modulos_do_endpoint.py`
- **Melhoria:** Adicionada a coluna `Total de Módulos Faltantes` nas abas `Módulos Desabilitados` e `Módulos Não Instalados` do arquivo Excel gerado. A coluna exibe a contagem numérica dos módulos listados para cada máquina, facilitando a priorização das correções.

---

#### Módulo “Controle avançado de ameaças” não encontrado no CSV
- **Arquivo:** `scripts/rotina/04_analise_de_modulos_do_endpoint.py`
- **Problema:** O módulo estava cadastrado como `'Controle avançado de ameaças'`, mas o nome real da coluna no CSV exportado pelo BitDefender é `'Controle avançado de ameaças (ATC)'`. Isso causava o resultado `(ausente no CSV)` para todos os endpoints analisados.
- **Solução:** Renomeado em duas ocorrências do arquivo:
  - Linha 27 (lista `MODULOS_OBRIGATORIOS_DESKTOP`): `'Controle avançado de ameaças'` → `'Controle avançado de ameaças (ATC)'`
  - Linha 91 (dicionário `modulos_criticos`): chave `'Controle avançado de ameaças'` → `'Controle avançado de ameaças (ATC)'`
