# --- CONTRATO DO PLUGIN (OBRIGATÓRIO) ---
NOME_ANALISE = "Análise de Scans dos Endpoints"
# -----------------------------------------

import pandas as pd
from datetime import datetime
import os

def analisar(df):
    """
    Análise de scan de endpoints: cria duas abas - todos os dados e apenas "Análise Completa".
    """
    
    try:
        # PREPARA DADOS
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        os.makedirs("relatorios_gerados/scan_endpoints", exist_ok=True)
        
        # MAPEAMENTO FLEXÍVEL DE COLUNAS
        mapeamento_colunas = {
            'Nome do Endpoint': ['Nome do Endpoint', 'Endpoint', 'Nome Endpoint', 'Computer Name'],
            'FQDN do Endpoint': ['FQDN do Endpoint', 'FQDN', 'Full Name', 'Nome Completo'],
            'Nome da Análise': ['Nome da Análise', 'Análise', 'Analysis Name', 'Nome Analise'],
            'Tipo de Análise': ['Tipo de Análise', 'Tipo', 'Analysis Type', 'Tipo Analise'],
            'Recorrência': ['Recorrência', 'Recorrencia', 'Frequency', 'Frequência'],
            'Análises Bem-Sucedidas': ['Análises Bem-Sucedidas', 'Bem-Sucedidas', 'Successful', 'Sucesso', 'Análises Bem Sucedidas', 'Analises Bem-Sucedidas', 'Análises bem sucedidas'],
            'Falhas em Análises': ['Falhas em Análises', 'Falhas', 'Failed', 'Erro', 'Falhas Análises', 'Falhas em Analises', 'Falhas em análises'],
            'Última verificação bem-sucedida - hora de início': ['Última verificação bem-sucedida - hora de início', 'Última verificação', 'Last Check', 'Ultimo Check', 'Última Verificação']
        }
        
        # ENCONTRA COLUNAS REAIS
        colunas_encontradas = {}
        colunas_nao_encontradas = []
        
        for nome_padrao, variacoes in mapeamento_colunas.items():
            encontrada = False
            for variacao in variacoes:
                if variacao in df.columns:
                    colunas_encontradas[nome_padrao] = variacao
                    encontrada = True
                    break
            
            if not encontrada:
                # Busca por palavras-chave (busca mais flexível)
                palavras_chave = nome_padrao.lower().replace('ã', 'a').replace('ç', 'c').split()
                for col in df.columns:
                    col_lower = col.lower().replace('ã', 'a').replace('ç', 'c')
                    if any(palavra in col_lower for palavra in palavras_chave if len(palavra) > 2):
                        colunas_encontradas[nome_padrao] = col
                        encontrada = True
                        break
            
            if not encontrada:
                colunas_nao_encontradas.append(nome_padrao)
        
        if not colunas_encontradas:
            return "❌ ERRO: Nenhuma das colunas necessárias foi encontrada no relatório."
        
        # SELECIONA COLUNAS ENCONTRADAS
        colunas_para_usar = list(colunas_encontradas.values())
        df_todos_dados = df[colunas_para_usar].copy()
        
        # Renomeia colunas para nomes padrão
        rename_dict = {v: k for k, v in colunas_encontradas.items()}
        df_todos_dados = df_todos_dados.rename(columns=rename_dict)
        
        # ABA 2: Apenas linhas com "Análise Completa"
        if 'Tipo de Análise' in df_todos_dados.columns:
            df_analise_completa = df_todos_dados[df_todos_dados['Tipo de Análise'].str.contains('Análise Completa', case=False, na=False)]
        else:
            return "❌ ERRO: Coluna 'Tipo de Análise' não encontrada no relatório."
        
        # GERA ARQUIVO EXCEL COM DUAS ABAS
        import sys
        sys.path.append('scripts')
        from excel_helper import salvar_multiplas_abas
        
        dados_abas = {
            'Todos os Dados': df_todos_dados,
            'Análise Completa': df_analise_completa
        }
        
        arquivo_final = salvar_multiplas_abas(
            dados_abas, 
            f"scan_endpoints_{timestamp}", 
            "relatorios_gerados/scan_endpoints"
        )
        
        # RESULTADO
        resultado = "✅ ANÁLISE DE SCAN DE ENDPOINTS\n"
        resultado += "=" * 50 + "\n\n"
        
        resultado += f"📊 RESUMO:\n"
        resultado += f"   • Total de registros (todos): {len(df_todos_dados)}\n"
        resultado += f"   • Total de registros com 'Análise Completa': {len(df_analise_completa)}\n"
        resultado += f"   • Colunas encontradas: {len(colunas_encontradas)}\n\n"
        
        resultado += f"📋 COLUNAS MAPEADAS:\n"
        for nome_padrao, nome_real in colunas_encontradas.items():
            if nome_padrao == nome_real:
                resultado += f"   ✅ {nome_padrao}\n"
            else:
                resultado += f"   🔄 {nome_padrao} ← '{nome_real}'\n"
        
        if colunas_nao_encontradas:
            resultado += f"\n❌ COLUNAS NÃO ENCONTRADAS:\n"
            for col in colunas_nao_encontradas:
                resultado += f"   • {col}\n"
        
        resultado += f"\n💾 ARQUIVO GERADO:\n"
        resultado += f"   • {arquivo_final}\n"
        resultado += f"     Aba 1: Todos os Dados ({len(df_todos_dados)} registros)\n"
        resultado += f"     Aba 2: Análise Completa ({len(df_analise_completa)} registros)\n\n"
        
        resultado += f"📋 Análise concluída em {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n"
        
        return resultado
        
    except Exception as e:
        return f"❌ ERRO: {str(e)}"