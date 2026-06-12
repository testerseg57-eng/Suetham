# --- CONTRATO DO PLUGIN (OBRIGATÓRIO) ---
NOME_ANALISE = "Extrair SO dos Endpoints KACE"
# -----------------------------------------
# Finalidade: Extrai Nome da Máquina e Sistema Operacional para JSON

import pandas as pd
import json
import os
from datetime import datetime

def analisar(df):
    """Extrai informações de máquinas e sistema operacional do KACE para JSON."""
    
    # Busca as colunas necessárias
    coluna_maquina = None
    coluna_so = None
    
    # Busca coluna da máquina
    for col in df.columns:
        if col.lower() == 'nome do sistema':
            coluna_maquina = col
            break
    
    # Busca coluna do sistema operacional
    for col in df.columns:
        if col.lower() == 'nome de so':
            coluna_so = col
            break
    
    if not coluna_maquina or not coluna_so:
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
    
    # Extrai dados únicos como dicionário {maquina: so}
    # Salva MÚLTIPLAS VARIAÇÕES do nome para facilitar busca
    maquinas_so = {}
    
    for _, row in df.iterrows():
        maquina_original = str(row.get(coluna_maquina, '')).strip()
        so = str(row.get(coluna_so, '')).strip()
        
        if maquina_original and maquina_original != 'nan':
            # Salva com nome original
            maquinas_so[maquina_original] = so
            
            # Salva com nome em maiúscula
            maquinas_so[maquina_original.upper()] = so
            
            # Salva com nome sem domínio
            nome_sem_dominio = maquina_original.split('.')[0]
            maquinas_so[nome_sem_dominio] = so
            maquinas_so[nome_sem_dominio.upper()] = so
            
            # Salva com nome normalizado (limpar_nome)
            nome_limpo = limpar_nome(maquina_original)
            if nome_limpo:
                maquinas_so[nome_limpo] = so
    
    # Salva em JSON - SOBRESCREVE arquivo existente
    os.makedirs("config", exist_ok=True)
    arquivo_json = "config/maquinas_so_kace.json"
    
    try:
        with open(arquivo_json, 'w', encoding='utf-8') as f:
            json.dump(maquinas_so, f, ensure_ascii=False, indent=2)
        
        # Resultado
        resultado = "✅ EXTRAÇÃO DE MÁQUINAS E SO DO KACE\n"
        resultado += "=" * 50 + "\n\n"
        resultado += f"📊 Total de entradas no JSON: {len(maquinas_so)}\n"
        resultado += f"📁 Arquivo JSON: {arquivo_json}\n\n"
        
        # Resumo por SO
        so_count = {}
        for so in maquinas_so.values():
            so_count[so] = so_count.get(so, 0) + 1
        
        resultado += "📈 RESUMO POR SISTEMA OPERACIONAL:\n"
        for so, count in sorted(so_count.items()):
            resultado += f"   • {so}: {count} entradas\n"
        
        resultado += "\nℹ️ Nota: Múltiplas variações de nome foram salvas para facilitar busca\n"
        
        return resultado
        
    except Exception as e:
        return f"❌ ERRO ao salvar JSON: {str(e)}"