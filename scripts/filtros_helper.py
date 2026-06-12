# -*- coding: utf-8 -*-
"""
Helper para Filtros de Colunas - BitDefender Report Analyzer
Permite que scripts usem filtros configurados pelo usuário
"""

import json
import os

def carregar_filtros_script(nome_script):
    """Carrega filtros configurados para um script específico."""
    try:
        if os.path.exists('config/filtros_colunas.json'):
            with open('config/filtros_colunas.json', 'r', encoding='utf-8') as f:
                filtros = json.load(f)
                return filtros.get(nome_script, [])
    except Exception as e:
        print(f"Erro ao carregar filtros: {e}")
    return []

def aplicar_filtros_colunas(df, nome_script, colunas_padrao=None):
    """
    Aplica filtros de colunas configurados pelo usuário.
    
    Args:
        df: DataFrame pandas
        nome_script: chave do script (ex: 'modulos_endpoint')
        colunas_padrao: lista de colunas padrão a excluir se não houver configuração
    
    Returns:
        DataFrame com colunas filtradas
    """
    # Carrega filtros configurados
    filtros_configurados = carregar_filtros_script(nome_script)
    
    # Se não há filtros configurados, usa padrão
    if not filtros_configurados and colunas_padrao:
        filtros_configurados = colunas_padrao
    
    # Aplica filtros
    if filtros_configurados:
        colunas_para_remover = []
        for filtro in filtros_configurados:
            # Busca exata
            if filtro in df.columns:
                colunas_para_remover.append(filtro)
            else:
                # Busca parcial (case insensitive)
                for coluna in df.columns:
                    if filtro.lower() in coluna.lower():
                        colunas_para_remover.append(coluna)
        
        # Remove colunas encontradas
        if colunas_para_remover:
            df = df.drop(columns=colunas_para_remover)
            print(f"Filtros aplicados: {colunas_para_remover}")
    
    return df

def obter_colunas_identificacao(df, nome_script):
    """
    Obtém colunas de identificação (não são módulos) baseado em configuração.
    
    Args:
        df: DataFrame pandas
        nome_script: chave do script
    
    Returns:
        Lista de colunas de identificação
    """
    # Carrega filtros configurados
    filtros_configurados = carregar_filtros_script(nome_script)
    
    # Se há filtros configurados, usa eles
    if filtros_configurados:
        colunas_identificacao = []
        for filtro in filtros_configurados:
            # Busca exata
            if filtro in df.columns:
                colunas_identificacao.append(filtro)
            else:
                # Busca parcial
                for coluna in df.columns:
                    if filtro.lower() in coluna.lower():
                        colunas_identificacao.append(coluna)
        return colunas_identificacao
    
    # Padrão para módulos do endpoint
    if nome_script == 'modulos_endpoint':
        return [
            'Nome do Endpoint', 'FQDN do Endpoint', 'IP', 'Sistema Operacional',
            'Modo de Análise', 'Criptografia', 'Controle de Dispositivos', 'Analisador Sandbox'
        ]
    
    return []

def listar_filtros_disponiveis():
    """Lista todos os filtros configurados."""
    try:
        if os.path.exists('config/filtros_colunas.json'):
            with open('config/filtros_colunas.json', 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        print(f"Erro ao listar filtros: {e}")
    return {}

def salvar_filtro_script(nome_script, colunas):
    """Salva filtro para um script específico."""
    try:
        # Carrega filtros existentes
        filtros = listar_filtros_disponiveis()
        
        # Atualiza filtro do script
        filtros[nome_script] = colunas if isinstance(colunas, list) else [colunas]
        
        # Salva
        os.makedirs('config', exist_ok=True)
        with open('config/filtros_colunas.json', 'w', encoding='utf-8') as f:
            json.dump(filtros, f, ensure_ascii=False, indent=2)
        
        return True
    except Exception as e:
        print(f"Erro ao salvar filtro: {e}")
        return False