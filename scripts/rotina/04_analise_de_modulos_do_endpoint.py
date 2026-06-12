# --- CONTRATO DO PLUGIN (OBRIGATÓRIO) ---
NOME_ANALISE = "Análise de Módulos do Endpoint"
# -----------------------------------------
# Finalidade: Identifica máquinas com módulos de segurança desabilitados
# Exemplo: Firewall, Antimalware, Controle de Acesso, etc.

import pandas as pd
import os
from datetime import datetime
import tkinter as tk
from tkinter import messagebox

# Colunas que não são módulos (são informações da máquina)
COLUNAS_DE_IDENTIFICACAO = [
    'Nome do Endpoint', 'FQDN do Endpoint', 'IP', 'Sistema Operacional',
    'Modo de Análise', 'Criptografia', 'Controle de Dispositivos', 'Hyper Detect', 'Sandbox Analyzer', 'Modo de Análise'
]

MODULOS_OBRIGATORIOS_DESKTOP = [
    'Antimalware',
    'Defesa contra ataques em rede',
    'Detecção antiexploit avançada',
    'Firewall',
    'Controle de Conteúdo',
    'Antiphishing',
    'Verificação de tráfego na Web',
    'Controle avançado de ameaças (ATC)',
    'Sensor EDR',
    'Hyper Detect',
    'Anti-Adulteração'
]

def analisar(df):
    """Identifica máquinas com módulos explicitamente desabilitados."""
    
    # Pergunta o tipo de análise
    root = tk.Tk()
    root.withdraw()  # Esconde a janela principal
    
    tipo_analise = messagebox.askyesnocancel(
        "Tipo de Análise",
        "Escolha o tipo de análise:\n\n" +
        "SIM = Desktop (remove coluna Controle de Dispositivos)\n" +
        "NÃO = Servidor (mantém todas as colunas)\n" +
        "CANCELAR = Cancelar análise"
    )
    
    root.destroy()
    
    if tipo_analise is None:  # Cancelou
        return "❌ Análise cancelada pelo usuário."
    
    eh_desktop = tipo_analise  # True = Desktop, False = Servidor
    tipo_str = "Desktop" if eh_desktop else "Servidor"
    
    # Carrega mapeamento de endpoints para SO
    import json
    endpoints_so = {}
    try:
        if os.path.exists('config/endpoints_so.json'):
            with open('config/endpoints_so.json', 'r', encoding='utf-8') as f:
                endpoints_so = json.load(f)
    except:
        pass
    
    maquinas_com_modulos_off = []
    maquinas_antimalware_nao_instalado = []
    
    # Percorre cada máquina do relatório
    for index, row in df.iterrows():
        modulos_desligados = []
        
        # Verifica cada coluna (cada coluna = um módulo)
        colunas_verificar = MODULOS_OBRIGATORIOS_DESKTOP if eh_desktop else [
            col for col in df.columns if col not in COLUNAS_DE_IDENTIFICACAO
        ]
        for nome_coluna in colunas_verificar:
            if nome_coluna not in df.columns:
                modulos_desligados.append(f"{nome_coluna} (ausente no CSV)")
                continue
            status_modulo = row.get(nome_coluna)
            # Considera apenas status EXPLICITAMENTE "Desabilitada"
            if isinstance(status_modulo, str) and status_modulo.strip() == 'Desabilitada':
                modulos_desligados.append(nome_coluna)
        
        # Verifica módulos específicos "Não instalado"
        modulos_nao_instalados = []
        modulos_criticos = {
            'Antimalware': 'Antimalware',
            'Defesa de Ataque de Rede': 'Defesa de Rede',
            'Controle avançado de ameaças (ATC)': 'Controle de Ameaças'
        }
        
        for modulo_nome, modulo_descricao in modulos_criticos.items():
            status = row.get(modulo_nome, '')
            if isinstance(status, str) and status.strip() == 'Não instalado':
                modulos_nao_instalados.append(modulo_descricao)
        
        if modulos_nao_instalados:
            endpoint = row.get('Nome do Endpoint', 'N/A')
            maquinas_antimalware_nao_instalado.append({
                "Nome": endpoint,
                "IP": row.get('IP', 'N/A'),
                "Módulos Não Instalados": ', '.join(modulos_nao_instalados),
                "Sistema Operacional": endpoints_so.get(endpoint, 'N/A')
            })
        
        if modulos_desligados:
            endpoint = row.get('Nome do Endpoint', 'N/A')
            maquinas_com_modulos_off.append({
                "Nome": endpoint,
                "IP": row.get('IP', 'N/A'),
                "Problemas": modulos_desligados,
                "Sistema Operacional": endpoints_so.get(endpoint, 'N/A')
            })
    
    # Gera arquivo Excel com os dados
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    os.makedirs("relatorios_gerados/modulos_desabilitados", exist_ok=True)
    
    # Remove colunas desnecessárias e adiciona coluna SO
    df_completo = df.copy()
    colunas_remover = [col for col in df_completo.columns if 'criptografia' in col.lower() or col == 'Modo de Análise' or col == 'Exchange']
    
    # Para Desktop, remove também a coluna Controle de Dispositivos
    if eh_desktop and 'Controle de Dispositivos' in df_completo.columns:
        colunas_remover.append('Controle de Dispositivos')
    
    if colunas_remover:
        df_completo = df_completo.drop(columns=colunas_remover)
    
    # Adiciona coluna Sistema Operacional baseada no mapeamento
    df_completo['Sistema Operacional Mapeado'] = df_completo['Nome do Endpoint'].map(endpoints_so).fillna('N/A')
    
    # Salva em Excel com múltiplas abas
    try:
        import sys
        sys.path.append('scripts')
        from excel_helper import salvar_multiplas_abas  # Função auxiliar para Excel
        
        # Aba 1: Todos os dados
        dados_abas = {'Dados Completos': df_completo}
        
        # Aba 2: Apenas máquinas com problemas (se houver)
        if maquinas_com_modulos_off:
            df_problemas = pd.DataFrame(maquinas_com_modulos_off)
            df_problemas['Total de Módulos Faltantes'] = df_problemas['Problemas'].apply(lambda x: len(x) if isinstance(x, list) else len(x.split(', ')))
            df_problemas['Problemas'] = df_problemas['Problemas'].apply(lambda x: ', '.join(x) if isinstance(x, list) else x)
            dados_abas['Módulos Desabilitados'] = df_problemas
        
        # Aba 3: Máquinas com módulos críticos não instalados
        if maquinas_antimalware_nao_instalado:
            df_antimalware = pd.DataFrame(maquinas_antimalware_nao_instalado)
            df_antimalware['Total de Módulos Faltantes'] = df_antimalware['Módulos Não Instalados'].apply(lambda x: len(x.split(', ')) if isinstance(x, str) else 0)
            dados_abas['Módulos Não Instalados'] = df_antimalware
        
        arquivo_excel = salvar_multiplas_abas(
            dados_abas,
            f"dados_de_modulos_{tipo_str.lower()}_{timestamp}",
            "relatorios_gerados/modulos_desabilitados"
        )
        arquivo_gerado = True
    except Exception as e:
        arquivo_gerado = False
        erro_arquivo = str(e)
    
    # Formata mensagem de resultado
    resultado_str = f"✅ ANÁLISE DE MÓDULOS - {tipo_str.upper()}\n"
    resultado_str += "=" * 50 + "\n\n"
    
    # Módulos desabilitados
    if not maquinas_com_modulos_off:
        resultado_str += "NENHUMA MAQUINA COM MODULOS DESABILITADOS\n\n"
        resultado_str += "Nenhuma maquina com modulos explicitamente desligados ('Desabilitada') foi encontrada.\n\n"
    else:
        resultado_str += f"ENCONTRADAS {len(maquinas_com_modulos_off)} MAQUINAS COM MODULOS DESLIGADOS\n\n"
        for i, maquina in enumerate(maquinas_com_modulos_off, 1):
            resultado_str += f"--- {i}: {maquina['Nome']} ---\n"
            resultado_str += f"  Modulos Desabilitados: {', '.join(maquina['Problemas'])}\n\n"
    
    # Módulos críticos não instalados
    if maquinas_antimalware_nao_instalado:
        resultado_str += f"ENCONTRADAS {len(maquinas_antimalware_nao_instalado)} MAQUINAS COM MÓDULOS CRÍTICOS NÃO INSTALADOS\n\n"
        for i, maquina in enumerate(maquinas_antimalware_nao_instalado, 1):
            resultado_str += f"--- {i}: {maquina['Nome']} ({maquina['IP']}) ---\n"
            resultado_str += f"  Módulos: {maquina['Módulos Não Instalados']}\n\n"
    else:
        resultado_str += "TODOS OS MÓDULOS CRÍTICOS ESTÃO INSTALADOS\n\n"
    
    # Informações sobre o arquivo gerado
    resultado_str += "ARQUIVO DE DADOS COMPLETOS:\n"
    if arquivo_gerado:
        resultado_str += f"Arquivo gerado: {arquivo_excel}\n"
        abas_geradas = ['Dados Completos']
        if maquinas_com_modulos_off:
            abas_geradas.append('Módulos Desabilitados')
        if maquinas_antimalware_nao_instalado:
            abas_geradas.append('Módulos Não Instalados')
        resultado_str += f"Abas: {', '.join(abas_geradas)}\n"
        resultado_str += f"Total de registros: {len(df_completo)}\n"
        if colunas_remover:
            resultado_str += f"Colunas removidas: {', '.join(colunas_remover)}\n"
        else:
            resultado_str += "Nenhuma coluna removida\n"
    else:
        resultado_str += f"Erro ao gerar arquivo: {erro_arquivo}\n"
    
    return resultado_str