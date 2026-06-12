# --- CONTRATO DO PLUGIN (OBRIGATÓRIO) ---
NOME_ANALISE = "Extrair SO dos Endpoints BitDefender"
# -----------------------------------------
# Finalidade: Extrai Nome do Endpoint e Tipo de Sistema Operacional para JSON

import pandas as pd
import json
import os
from datetime import datetime

def analisar(df):
    """Extrai informações de endpoints e sistema operacional para JSON."""
    
    # Busca as colunas necessárias
    coluna_endpoint = None
    coluna_so = None
    
    # Busca coluna do endpoint
    for col in df.columns:
        if 'nome do endpoint' in col.lower():
            coluna_endpoint = col
            break
    
    # Busca coluna do sistema operacional
    for col in df.columns:
        if 'tipo de sistema operacional' in col.lower():
            coluna_so = col
            break
    
    if not coluna_endpoint or not coluna_so:
        return f"❌ ERRO: Colunas necessárias não encontradas.\nColunas disponíveis: {', '.join(df.columns)}"
    
    # Função para normalizar nomes (mesma lógica dos scripts de análise)
    def limpar_nome(nome):
        if pd.isna(nome) or nome == '':
            return ''
        nome = str(nome).upper().strip()
        sufixos = ['.LOCAL.INATEL.BR', '.INATEL.BR', '.LOCAL', '.CORP', '.DOMAIN']
        for sufixo in sufixos:
            if nome.endswith(sufixo):
                nome = nome[:-len(sufixo)]
        return nome.strip()
    
    # Extrai dados únicos como dicionário {endpoint: so}
    # Salva MÚLTIPLAS VARIAÇÕES do nome para facilitar busca
    endpoints_so = {}
    
    for _, row in df.iterrows():
        endpoint_original = str(row.get(coluna_endpoint, '')).strip()
        so = str(row.get(coluna_so, '')).strip()
        
        if endpoint_original and endpoint_original != 'nan':
            # Salva com nome original
            endpoints_so[endpoint_original] = so
            
            # Salva com nome em maiúscula
            endpoints_so[endpoint_original.upper()] = so
            
            # Salva com nome sem domínio
            nome_sem_dominio = endpoint_original.split('.')[0]
            endpoints_so[nome_sem_dominio] = so
            endpoints_so[nome_sem_dominio.upper()] = so
            
            # Salva com nome normalizado (limpar_nome)
            nome_limpo = limpar_nome(endpoint_original)
            if nome_limpo:
                endpoints_so[nome_limpo] = so
    
    # Salva em JSON - SOBRESCREVE arquivo existente
    os.makedirs("config", exist_ok=True)
    arquivo_json = "config/endpoints_so.json"
    
    try:
        with open(arquivo_json, 'w', encoding='utf-8') as f:
            json.dump(endpoints_so, f, ensure_ascii=False, indent=2)
        
        # Resultado
        resultado = "✅ EXTRAÇÃO DE ENDPOINTS E SO\n"
        resultado += "=" * 50 + "\n\n"
        resultado += f"📊 Total de entradas no JSON: {len(endpoints_so)}\n"
        resultado += f"📁 Arquivo JSON: {arquivo_json}\n\n"
        
        # Resumo por SO
        so_count = {}
        for so in endpoints_so.values():
            so_count[so] = so_count.get(so, 0) + 1
        
        resultado += "📈 RESUMO POR SISTEMA OPERACIONAL:\n"
        for so, count in sorted(so_count.items()):
            resultado += f"   • {so}: {count} entradas\n"
        
        resultado += "\nℹ️ Nota: Múltiplas variações de nome foram salvas para facilitar busca\n"
        
        return resultado
        
    except Exception as e:
        return f"❌ ERRO ao salvar JSON: {str(e)}"