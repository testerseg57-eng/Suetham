# --- CONTRATO DO PLUGIN (OBRIGATÓRIO) ---
NOME_ANALISE = "Endpoints sem KACE"
# -----------------------------------------

import pandas as pd
from datetime import datetime, timedelta
import os

def analisar(df_primeiro, df_segundo=None):
    """
    Identifica endpoints do BitDefender que não estão no KACE.
    Lógica: BitDefender - KACE = Endpoints não gerenciados
    """
    
    try:
        if df_segundo is None:
            return "❌ ERRO: É necessário fornecer dois arquivos\n\n📋 ORDEM: Qualquer ordem (detecção automática)"
        
        # DETECTA AUTOMATICAMENTE QUAL É KACE E QUAL É BITDEFENDER
        kace_cols = ['Nome do sistema', 'Último inventário']
        bitdefender_cols = ['Nome do Endpoint', 'FQDN do Endpoint', 'Última Visualização']
        
        primeiro_kace_score = sum(1 for col in kace_cols if col in df_primeiro.columns)
        primeiro_bitdefender_score = sum(1 for col in bitdefender_cols if col in df_primeiro.columns)
        
        segundo_kace_score = sum(1 for col in kace_cols if col in df_segundo.columns)
        segundo_bitdefender_score = sum(1 for col in bitdefender_cols if col in df_segundo.columns)
        
        if primeiro_kace_score > primeiro_bitdefender_score:
            df_kace = df_primeiro
            df_bitdefender = df_segundo
            arquivo_ordem = "1º=KACE, 2º=BitDefender"
        else:
            df_kace = df_segundo
            df_bitdefender = df_primeiro
            arquivo_ordem = "1º=BitDefender, 2º=KACE"
        
        if 'Nome do sistema' not in df_kace.columns:
            return "❌ ERRO: Arquivo KACE não encontrado ou inválido"
        
        if 'Nome do Endpoint' not in df_bitdefender.columns:
            return "❌ ERRO: Arquivo BitDefender não encontrado ou inválido"
        
        # APLICA FILTROS NO KACE
        df_kace_filtrado = df_kace.copy()
        maquinas_removidas_data = 0
        maquinas_removidas_bwx = 0
        
        # Remove máquinas BWX
        if 'Nome do sistema' in df_kace_filtrado.columns:
            maquinas_removidas_bwx = len(df_kace_filtrado[df_kace_filtrado['Nome do sistema'].str.contains('BWX', case=False, na=False)])
            df_kace_filtrado = df_kace_filtrado[~df_kace_filtrado['Nome do sistema'].str.contains('BWX', case=False, na=False)]
        
        # APLICA FILTROS NO BITDEFENDER (sem filtro de data ainda)
        df_bitdefender_filtrado = df_bitdefender.copy()
        endpoints_removidos_data = 0
        endpoints_removidos_srv = 0
        
        # Remove endpoints com "SRV" no nome
        if 'Nome do Endpoint' in df_bitdefender_filtrado.columns:
            endpoints_removidos_srv = len(df_bitdefender_filtrado[df_bitdefender_filtrado['Nome do Endpoint'].str.contains('SRV', case=False, na=False)])
            df_bitdefender_filtrado = df_bitdefender_filtrado[~df_bitdefender_filtrado['Nome do Endpoint'].str.contains('SRV', case=False, na=False)]
        
        # TRATAMENTO DOS DADOS
        def limpar_nome(nome):
            if pd.isna(nome) or nome == '':
                return ''
            nome = str(nome).upper().strip()
            # Remove sufixos de domínio
            sufixos = ['.LOCAL.INATEL.BR', '.INATEL.BR', '.LOCAL', '.CORP', '.DOMAIN']
            for sufixo in sufixos:
                if nome.endswith(sufixo):
                    nome = nome[:-len(sufixo)]
            # Remove espaços extras
            nome = nome.strip()
            return nome
        
        # COMPARAÇÃO: Máquinas do KACE que NÃO estão no BitDefender
        kace_machines = set(df_kace_filtrado['Nome do sistema'].apply(limpar_nome))
        kace_machines = {nome for nome in kace_machines if nome and nome.strip()}
        
        bitdefender_fqdn = set(df_bitdefender_filtrado['FQDN do Endpoint'].apply(limpar_nome))
        bitdefender_nome = set(df_bitdefender_filtrado['Nome do Endpoint'].apply(limpar_nome))
        bitdefender_machines = bitdefender_fqdn.union(bitdefender_nome)
        bitdefender_machines = {nome for nome in bitdefender_machines if nome and nome.strip()}
        
        # Endpoints do BitDefender que NÃO estão no KACE
        endpoints_sem_kace = bitdefender_machines - kace_machines
        
        # AGORA aplica filtro de data nos endpoints sem KACE
        # Remove endpoints que tiveram última visualização > 7 dias
        if 'Última Visualização' in df_bitdefender.columns:
            df_bitdefender['Data_Visualizacao'] = pd.to_datetime(
                df_bitdefender['Última Visualização'].replace('Online', pd.NaT), 
                format='%d %B %Y, %H:%M:%S', 
                errors='coerce'
            )
            
            data_limite = datetime.now() - timedelta(days=7)
            
            # Filtra endpoints com visualização recente ou "Online"
            bitdefender_recentes = df_bitdefender[
                (df_bitdefender['Data_Visualizacao'].isna()) |  # "Online" ou inválidos
                (df_bitdefender['Data_Visualizacao'] >= data_limite)  # Recentes
            ]
            
            bitdefender_recentes_fqdn = set(bitdefender_recentes['FQDN do Endpoint'].apply(limpar_nome))
            bitdefender_recentes_nome = set(bitdefender_recentes['Nome do Endpoint'].apply(limpar_nome))
            bitdefender_recentes_machines = bitdefender_recentes_fqdn.union(bitdefender_recentes_nome)
            bitdefender_recentes_machines = {nome for nome in bitdefender_recentes_machines if nome and nome.strip()}
            
            # Endpoints sem KACE que tiveram visualização recente
            endpoints_sem_kace_recentes = endpoints_sem_kace.intersection(bitdefender_recentes_machines)
            endpoints_removidos_data = len(endpoints_sem_kace) - len(endpoints_sem_kace_recentes)
            
            # Usa apenas os endpoints com visualização recente
            endpoints_sem_kace = endpoints_sem_kace_recentes
        
        # Carrega mapeamento de endpoints para SO do BitDefender
        import json
        endpoints_so_bd = {}
        try:
            if os.path.exists('config/endpoints_so.json'):
                with open('config/endpoints_so.json', 'r', encoding='utf-8') as f:
                    endpoints_so_bd = json.load(f)
        except:
            pass
        
        # Carrega lista de endpoints para excluir
        endpoints_excluir = set()
        endpoints_removidos_exclusao = 0
        try:
            if os.path.exists('config/endpoints_excluir.json'):
                with open('config/endpoints_excluir.json', 'r', encoding='utf-8') as f:
                    lista_exclusao = json.load(f)
                    # Normaliza os nomes para comparação
                    endpoints_excluir = {limpar_nome(nome) for nome in lista_exclusao}
        except:
            pass
        
        # Remove endpoints da lista de exclusão
        if endpoints_excluir:
            endpoints_antes_exclusao = len(endpoints_sem_kace)
            endpoints_sem_kace = endpoints_sem_kace - endpoints_excluir
            endpoints_removidos_exclusao = endpoints_antes_exclusao - len(endpoints_sem_kace)
        
        # Função para buscar SO do endpoint
        def buscar_so_endpoint(nome_endpoint):
            # Estratégia 1: Nome exato
            if nome_endpoint in endpoints_so_bd:
                return endpoints_so_bd[nome_endpoint]
            
            # Estratégia 2: Nome em maiúscula
            nome_upper = nome_endpoint.upper()
            if nome_upper in endpoints_so_bd:
                return endpoints_so_bd[nome_upper]
            
            # Estratégia 3: Remove domínio e tenta novamente
            nome_sem_dominio = nome_endpoint.split('.')[0].upper()
            if nome_sem_dominio in endpoints_so_bd:
                return endpoints_so_bd[nome_sem_dominio]
            
            # Estratégia 4: Busca case-insensitive em todas as chaves
            for key in endpoints_so_bd.keys():
                if key.upper() == nome_upper:
                    return endpoints_so_bd[key]
                if key.upper() == nome_sem_dominio:
                    return endpoints_so_bd[key]
            
            # Estratégia 5: Busca usando a função limpar_nome
            nome_limpo_busca = limpar_nome(nome_endpoint)
            for key in endpoints_so_bd.keys():
                key_limpo = limpar_nome(key)
                if nome_limpo_busca == key_limpo:
                    return endpoints_so_bd[key]
            
            return 'N/A'
        
        # GERA ARQUIVO EXCEL COM MÚLTIPLAS ABAS
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        import sys
        sys.path.append('scripts')
        from excel_helper import salvar_multiplas_abas
        
        # Cria DataFrame com endpoints e seus SOs
        endpoints_resultado = []
        for endpoint in sorted(list(endpoints_sem_kace)):
            # Busca o nome original do endpoint no BitDefender para obter o SO
            nome_original = None
            for _, row in df_bitdefender_filtrado.iterrows():
                if (limpar_nome(row.get('Nome do Endpoint', '')) == endpoint or 
                    limpar_nome(row.get('FQDN do Endpoint', '')) == endpoint):
                    nome_original = row.get('Nome do Endpoint', endpoint)
                    break
            
            if not nome_original:
                nome_original = endpoint
            
            so = buscar_so_endpoint(nome_original)
            endpoints_resultado.append({
                'Endpoint': nome_original,
                'Sistema Operacional': so
            })
        
        df_resultado = pd.DataFrame(endpoints_resultado)
        
        # Prepara CSV BitDefender filtrado com apenas as colunas necessárias
        colunas_desejadas = ['Nome do Endpoint', 'Versão do sistema operacional', 'Tipo de sistema operacional']
        df_bitdefender_export = df_bitdefender[colunas_desejadas].copy() if all(col in df_bitdefender.columns for col in colunas_desejadas) else df_bitdefender.copy()
        
        # Cria abas com informações adicionais
        # Remove linhas completamente vazias do CSV BitDefender
        df_bitdefender_export = df_bitdefender_export.dropna(how='all')
        
        dados_abas = {
            'CSV BitDefender Completo': df_bitdefender_export,
            'Endpoints sem KACE': df_resultado
        }
        
        arquivo_final = salvar_multiplas_abas(
            dados_abas,
            f"sem_kace_{timestamp}",
            "relatorios_gerados/endpoints_sem_kace"
        )
        
        # RESULTADO
        resultado = "🔍 ENDPOINTS SEM KACE\n"
        resultado += "=" * 40 + "\n\n"
        resultado += f"📊 RESUMO:\n"
        resultado += f"   • KACE: {len(df_kace)} → {len(df_kace_filtrado)} após filtros\n"
        resultado += f"   • BitDefender: {len(df_bitdefender)} endpoints\n"
        resultado += f"   • Endpoints sem KACE: {len(endpoints_sem_kace)}\n\n"
        
        resultado += f"🗓️ Filtros aplicados:\n"
        if maquinas_removidas_data > 0:
            resultado += f"   • KACE: {maquinas_removidas_data} máquinas com inventário > 7 dias\n"
        if maquinas_removidas_bwx > 0:
            resultado += f"   • KACE: {maquinas_removidas_bwx} máquinas BWX\n"
        if endpoints_removidos_srv > 0:
            resultado += f"   • BitDefender: {endpoints_removidos_srv} endpoints com SRV\n"
        if endpoints_removidos_exclusao > 0:
            resultado += f"   • BitDefender: {endpoints_removidos_exclusao} endpoints na lista de exclusão\n"
        if endpoints_removidos_data > 0:
            resultado += f"   • BitDefender: {endpoints_removidos_data} endpoints inativos > 7 dias\n"
        resultado += "\n"
        
        resultado += f"💾 ARQUIVO GERADO:\n   • {arquivo_final}\n"
        resultado += f"     Abas: CSV BitDefender Completo, Endpoints sem KACE\n\n"
        
        if endpoints_sem_kace:
            resultado += f"🟡 ENDPOINTS SEM KACE:\n"
            for endpoint in sorted(list(endpoints_sem_kace))[:20]:
                resultado += f"   • {endpoint}\n"
            if len(endpoints_sem_kace) > 20:
                resultado += f"   ... e mais {len(endpoints_sem_kace) - 20} endpoints\n"
        else:
            resultado += "✅ Todos os endpoints do BitDefender estão no KACE!\n"
        
        return resultado
        
    except Exception as e:
        return f"❌ ERRO: {str(e)}"