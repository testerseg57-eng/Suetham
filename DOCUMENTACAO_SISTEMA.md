# DOCUMENTAÇÃO DO SISTEMA - ANALISADOR BITDEFENDER

## ESTRUTURA GERAL

### Arquivos de Configuração (pasta config/)
- `maquinas_so_kace.json` - Mapeamento de máquinas KACE → Sistema Operacional
- `endpoints_so.json` - Mapeamento de endpoints BitDefender → Sistema Operacional
- `filtros_kace.json` - Filtros para excluir máquinas (ex: BWX, SRV)
- `endpoints_excluir.json` - Lista de endpoints específicos para excluir

### Scripts de Extração (pasta scripts/gerais/)
1. **10_extrair_so_kace.py**
   - Lê CSV do KACE
   - Extrai: "Nome do sistema" + "Nome de SO"
   - Salva em: `config/maquinas_so_kace.json`
   - Formato: `{"MAQUINA1": "Windows 10", "MAQUINA2": "Windows Server 2019"}`

2. **13_extrair_endpoints_so.py**
   - Lê CSV do BitDefender
   - Extrai: "Nome do Endpoint" + "Tipo de sistema operacional"
   - Salva em: `config/endpoints_so.json`
   - Formato: `{"ENDPOINT1": "Windows", "ENDPOINT2": "Linux"}`

### Scripts de Análise (pasta scripts/rotina/)

#### 08_maquinas_sem_bitdefender.py
**Objetivo**: Encontrar máquinas no KACE que não têm BitDefender instalado

**Fluxo**:
1. Carrega `maquinas_so_kace.json` para mapear SO
2. Recebe 2 arquivos: KACE + BitDefender
3. Remove máquinas BWX do KACE
4. Compara nomes (com normalização)
5. Filtra apenas máquinas ativas (último inventário < 7 dias)
6. Gera Excel com coluna "Sistema Operacional"

**Problema Atual**: O mapeamento de SO não está funcionando corretamente

**Função de Busca de SO**: `buscar_so(nome_original)`
- Tenta 5 estratégias diferentes para encontrar o SO
- Usa o arquivo `maquinas_so_kace.json`

#### 09_endpoints_sem_kace.py
**Objetivo**: Encontrar endpoints no BitDefender que não estão no KACE

**Fluxo**:
1. Carrega `endpoints_so.json` para mapear SO
2. Recebe 2 arquivos: KACE + BitDefender
3. Remove endpoints com "SRV" no nome
4. Remove endpoints da lista de exclusão
5. Compara nomes (com normalização)
6. Filtra apenas endpoints ativos (última visualização < 7 dias)
7. Gera Excel com coluna "Sistema Operacional"

**Problema Atual**: O mapeamento de SO não está funcionando corretamente

**Função de Busca de SO**: `buscar_so_endpoint(nome_endpoint)`
- Tenta 5 estratégias diferentes para encontrar o SO
- Usa o arquivo `endpoints_so.json`

## NORMALIZAÇÃO DE NOMES

Ambos os scripts usam a função `limpar_nome()` para normalizar nomes:
- Converte para MAIÚSCULA
- Remove domínios (.LOCAL.INATEL.BR, .INATEL.BR, etc)
- Remove espaços extras

**Exemplo**:
- Input: "MAQUINA-01.LOCAL.INATEL.BR"
- Output: "MAQUINA-01"

## PROBLEMA IDENTIFICADO

Os arquivos JSON de mapeamento (`maquinas_so_kace.json` e `endpoints_so.json`) são gerados com os nomes ORIGINAIS das máquinas/endpoints (com domínio completo).

Porém, os scripts de análise fazem a busca usando nomes NORMALIZADOS (sem domínio).

**Solução**: Os scripts de análise já têm 5 estratégias de busca, mas precisam ser melhorados para garantir que encontrem o SO mesmo com variações de nome.

## ESTRATÉGIAS DE BUSCA ATUAIS

1. Nome exato
2. Nome em maiúscula
3. Remove domínio e tenta novamente
4. Busca case-insensitive em todas as chaves
5. Busca usando função limpar_nome()

## RECOMENDAÇÕES

1. Os scripts de extração devem salvar MÚLTIPLAS variações do nome:
   - Nome original completo
   - Nome sem domínio
   - Nome normalizado (limpar_nome)

2. Os scripts de análise devem buscar em todas as variações

3. Adicionar logs de debug para identificar quando o mapeamento falha
