# --- CONTRATO DO PLUGIN (OBRIGATÓRIO) ---
NOME_ANALISE = "Máquinas sem BitDefender"
# -----------------------------------------

import pandas as pd
from datetime import datetime, timedelta
import os

def analisar(df_primeiro, df_segundo=None):
    """Identifica máquinas no KACE que não possuem BitDefender instalado."""
    try:
        # Carrega mapeamento de máquinas para SO do KACE
        import json
        maquinas_so_kace = {}
        try:
            if os.path.exists('config/maquinas_so_kace.json'):
                with open('config/maquinas_so_kace.json', 'r', encoding='utf-8') as f:
                    maquinas_so_kace = json.load(f)
        except:
            pass
        # Valida se recebeu 2 arquivos
        if df_segundo is None:
            return "❌ ERRO: É necessário fornecer dois arquivos\n\n📋 ORDEM CORRETA:\n   1º arquivo: KACE\n   2º arquivo: Bitdefender"
        
        # Define colunas características de cada sistema para detecção automática
        kace_cols = ['Nome do sistema', 'Último inventário']
        bitdefender_cols = ['Nome do Endpoint', 'FQDN do Endpoint']
        
        primeiro_kace_score = sum(1 for col in kace_cols if col in df_primeiro.columns)
        primeiro_bitdefender_score = sum(1 for col in bitdefender_cols if col in df_primeiro.columns)
        
        segundo_kace_score = sum(1 for col in kace_cols if col in df_segundo.columns)
        segundo_bitdefender_score = sum(1 for col in bitdefender_cols if col in df_segundo.columns)
        
        # Identifica qual arquivo é KACE e qual é BitDefender baseado nas colunas
        if primeiro_kace_score >= 1 and segundo_bitdefender_score >= 1:
            df_kace = df_primeiro
            df_bitdefender = df_segundo
            ordem_detectada = "1º=KACE, 2º=BitDefender"
        elif primeiro_bitdefender_score >= 1 and segundo_kace_score >= 1:
            df_kace = df_segundo
            df_bitdefender = df_primeiro
            ordem_detectada = "1º=BitDefender, 2º=KACE"
        else:
            return f"❌ ERRO: Não foi possível identificar os arquivos automaticamente\n\n📋 Colunas encontradas:\n   1º arquivo: {list(df_primeiro.columns)[:5]}\n   2º arquivo: {list(df_segundo.columns)[:5]}"
        
        # Valida se as colunas obrigatórias existem
        if 'Nome do sistema' not in df_kace.columns:
            return "❌ ERRO: Arquivo KACE não contém a coluna 'Nome do sistema'"
        
        if 'Nome do Endpoint' not in df_bitdefender.columns:
            return "❌ ERRO: Arquivo BitDefender não contém a coluna 'Nome do Endpoint'"
        
        # Função auxiliar: normaliza nomes de máquinas para comparação
        # Remove domínios, espaços e caracteres especiais
        def limpar_nome(nome):
            if pd.isna(nome) or nome == '':
                return ''
            nome = str(nome).upper().strip()
            sufixos = ['.LOCAL.INATEL.BR', '.INATEL.BR', '.LOCAL', '.CORP', '.DOMAIN']
            for sufixo in sufixos:
                if nome.endswith(sufixo):
                    nome = nome[:-len(sufixo)]
                    break
            nome = nome.replace(' ', '').replace('-', '').replace('_', '')
            
            return nome.strip()
        
        # Função auxiliar: verifica se um nome do KACE existe no BitDefender
        # Usa comparação flexível para evitar falsos positivos
        def match_rigoroso(nome_kace, nomes_bd):
            nome_kace_limpo = limpar_nome(nome_kace)
            
            for nome_bd in nomes_bd:
                nome_bd_limpo = limpar_nome(nome_bd)
                if nome_kace_limpo == nome_bd_limpo:
                    return True
                if (nome_kace_limpo.replace('-', '').replace('_', '') == 
                    nome_bd_limpo.replace('-', '').replace('_', '')):
                    return True
            
            return False
        
        # ETAPA 1: Remove máquinas BWX do KACE (não precisam de BitDefender)
        df_kace_limpo = df_kace[~df_kace['Nome do sistema'].str.contains('BWX', case=False, na=False)]
        maquinas_removidas_bwx = len(df_kace) - len(df_kace_limpo)
        
        # ETAPA 2: Coleta todos os nomes de máquinas do BitDefender
        bd_nomes_originais = list(df_bitdefender['Nome do Endpoint'].dropna())
        if 'FQDN do Endpoint' in df_bitdefender.columns:
            bd_nomes_originais.extend(list(df_bitdefender['FQDN do Endpoint'].dropna()))
        
        # ETAPA 3: Identifica máquinas que existem no KACE mas não no BitDefender
        maquinas_apenas_kace = set()
        
        for _, row in df_kace_limpo.iterrows():
            nome_kace = row['Nome do sistema']
            if pd.isna(nome_kace) or len(str(nome_kace).strip()) < 3:
                continue
            
            # Se não encontrou match no BitDefender, adiciona na lista
            if not match_rigoroso(nome_kace, bd_nomes_originais):
                maquinas_apenas_kace.add(limpar_nome(nome_kace))
        
        # ETAPA 4: Filtra apenas máquinas ativas (último inventário < 7 dias)
        maquinas_sem_bitdefender = set()
        maquinas_removidas_data = 0
        
        if 'Último inventário' in df_kace_limpo.columns and maquinas_apenas_kace:
            df_kace_temp = df_kace_limpo.copy()
            
            # Converte coluna de data para formato datetime
            df_kace_temp['Data_Inventario'] = pd.to_datetime(
                df_kace_temp['Último inventário'], 
                format='%d-%m-%Y %H:%M:%S',
                errors='coerce'
            )
            
            df_kace_temp['Nome_Limpo'] = df_kace_temp['Nome do sistema'].apply(limpar_nome)
            data_limite = datetime.now() - timedelta(days=7)
            
            # Para cada máquina, verifica se está ativa (inventário recente)
            for maquina in maquinas_apenas_kace:
                mask = df_kace_temp['Nome_Limpo'] == maquina
                datas_maquina = df_kace_temp[mask]['Data_Inventario'].dropna()
                
                if len(datas_maquina) > 0:
                    ultima_data = datas_maquina.max()
                    if ultima_data >= data_limite:
                        maquinas_sem_bitdefender.add(maquina)
                    else:
                        maquinas_removidas_data += 1
                else:
                    maquinas_sem_bitdefender.add(maquina)
        else:
            # Se não tem coluna de data, considera todas as máquinas
            maquinas_sem_bitdefender = maquinas_apenas_kace
        
        # ETAPA 5: Gera relatório Excel com os resultados
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        import sys
        sys.path.append('scripts')
        from excel_helper import salvar_multiplas_abas
        
        # Função para buscar SO com múltiplas estratégias
        def buscar_so(nome_original):
            # Estratégia 1: Nome exato
            if nome_original in maquinas_so_kace:
                return maquinas_so_kace[nome_original]
            
            # Estratégia 2: Nome em maiúscula
            nome_upper = nome_original.upper()
            if nome_upper in maquinas_so_kace:
                return maquinas_so_kace[nome_upper]
            
            # Estratégia 3: Remove domínio e tenta novamente
            nome_sem_dominio = nome_original.split('.')[0].upper()
            if nome_sem_dominio in maquinas_so_kace:
                return maquinas_so_kace[nome_sem_dominio]
            
            # Estratégia 4: Busca case-insensitive em todas as chaves
            for key in maquinas_so_kace.keys():
                if key.upper() == nome_upper:
                    return maquinas_so_kace[key]
                if key.upper() == nome_sem_dominio:
                    return maquinas_so_kace[key]
            
            # Estratégia 5: Busca usando a função limpar_nome (mesma lógica do matching)
            nome_limpo_busca = limpar_nome(nome_original)
            for key in maquinas_so_kace.keys():
                key_limpo = limpar_nome(key)
                if nome_limpo_busca == key_limpo:
                    return maquinas_so_kace[key]
            
            return 'N/A'
        
        # Cria DataFrame com os resultados (mantém nomes originais)
        maquinas_resultado = []
        for _, row in df_kace_limpo.iterrows():
            nome_limpo = limpar_nome(row['Nome do sistema'])
            if nome_limpo in maquinas_sem_bitdefender:
                nome_original = row['Nome do sistema']
                # Busca SO usando múltiplas estratégias
                so = buscar_so(nome_original)
                maquinas_resultado.append({
                    'Máquina': nome_original,
                    'Sistema Operacional': so
                })
        
        df_resultado = pd.DataFrame(maquinas_resultado)
        
        # Prepara dados para múltiplas abas no Excel
        # Remove linhas completamente vazias do CSV KACE
        df_kace_limpo_csv = df_kace.dropna(how='all')
        
        dados_abas = {
            'CSV KACE Completo': df_kace_limpo_csv,
            'Máquinas sem BitDefender': df_resultado,
            'Resumo': pd.DataFrame({
                'Métrica': [
                    'Total KACE (original)',
                    'Removidas BWX',
                    'Total KACE (limpo)',
                    'Total BitDefender',
                    'Máquinas apenas no KACE',
                    'Removidas por data antiga',
                    'RESULTADO: Sem BitDefender (ativas)'
                ],
                'Valor': [
                    len(df_kace),
                    maquinas_removidas_bwx,
                    len(df_kace_limpo),
                    len(df_bitdefender),
                    len(maquinas_apenas_kace),
                    maquinas_removidas_data,
                    len(maquinas_sem_bitdefender)
                ]
            })
        }
        
        arquivo_final = salvar_multiplas_abas(
            dados_abas,
            f"sem_bitdefender_simples_{timestamp}",
            "relatorios_gerados"
        )
        
        # ETAPA 6: Formata mensagem de resultado para exibição
        # Mostra estatísticas de cada etapa do processo
        resultado = "🚨 MÁQUINAS SEM BITDEFENDER (LÓGICA SIMPLES)\n"
        resultado += "=" * 50 + "\n\n"
        resultado += f"🔍 DETECÇÃO AUTOMÁTICA: {ordem_detectada}\n\n"
        resultado += f"📊 FLUXO DA ANÁLISE:\n"
        resultado += f"   1. KACE original: {len(df_kace)} máquinas\n"
        resultado += f"   2. Remove BWX: -{maquinas_removidas_bwx} = {len(df_kace_limpo)} máquinas\n"
        resultado += f"   3. BitDefender: {len(df_bitdefender)} endpoints\n"
        resultado += f"   4. Apenas no KACE: {len(maquinas_apenas_kace)} máquinas\n"
        resultado += f"   5. Remove antigas (>7 dias): -{maquinas_removidas_data}\n"
        resultado += f"   6. RESULTADO FINAL: {len(maquinas_sem_bitdefender)} máquinas ativas sem BitDefender\n\n"
        
        resultado += f"💾 ARQUIVO GERADO: {arquivo_final}\n\n"
        
        # Lista as primeiras 15 máquinas encontradas
        if maquinas_sem_bitdefender:
            resultado += f"🔴 MÁQUINAS ATIVAS SEM BITDEFENDER:\n"
            for maquina in sorted(list(maquinas_sem_bitdefender))[:15]:
                resultado += f"   • {maquina}\n"
            if len(maquinas_sem_bitdefender) > 15:
                resultado += f"   ... e mais {len(maquinas_sem_bitdefender) - 15} máquinas\n"
        else:
            resultado += "✅ Todas as máquinas ativas do KACE possuem BitDefender!\n"
        
        return resultado
        
    except Exception as e:
        return f"❌ ERRO: {str(e)}"