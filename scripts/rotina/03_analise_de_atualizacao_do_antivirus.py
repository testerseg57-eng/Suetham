# -*- coding: utf-8 -*-
# PLUGIN PARA O ANALISADOR GRÁFICO
# Finalidade: Identifica endpoints com versões desatualizadas do BitDefender
# Compara versão instalada com versões mais recentes definidas pelo usuário

# --- CONTRATO DO PLUGIN (OBRIGATÓRIO) ---
NOME_ANALISE = "Análise de Atualização do Antivírus"
# -----------------------------------------

import pandas as pd
import tkinter as tk
from tkinter import simpledialog, messagebox
import os
import json
from datetime import datetime

def carregar_versoes():
    """Carrega versões salvas do arquivo de configuração."""
    try:
        if os.path.exists('config/versoes_bitdefender.json'):
            with open('config/versoes_bitdefender.json', 'r') as f:
                return json.load(f)
    except:
        pass
    return []

def salvar_versoes(versoes):
    """Salva versões no arquivo para reutilização futura."""
    try:
        os.makedirs('config', exist_ok=True)
        with open('config/versoes_bitdefender.json', 'w') as f:
            json.dump(versoes, f)
    except Exception as e:
        print(f"Erro ao salvar: {e}")

def solicitar_versoes(versoes_antigas=None):
    """Solicita ao usuário as 3 versões mais recentes do BitDefender."""
    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    root.update()
    
    # Define os sistemas operacionais para cada posição
    sistemas = ["Windows", "Linux", "macOS"]
    
    versoes = []
    try:
        for i in range(3):
            # Cria janela customizada com texto copiável
            dialog = tk.Toplevel(root)
            dialog.title(f"Versão BitDefender - {sistemas[i]}")
            dialog.geometry("450x280")
            dialog.resizable(False, False)
            dialog.attributes('-topmost', True)
            dialog.grab_set()
            
            # Centraliza
            dialog.update_idletasks()
            x = (dialog.winfo_screenwidth() // 2) - 225
            y = (dialog.winfo_screenheight() // 2) - 140
            dialog.geometry(f"450x280+{x}+{y}")
            
            frame = tk.Frame(dialog, padx=20, pady=20)
            frame.pack(fill="both", expand=True)
            
            # Label com sistema operacional destacado
            tk.Label(frame, text=f"Versão do BitDefender para {sistemas[i]}", 
                    font=('Arial', 12, 'bold'), fg="#2c3e50").pack(anchor="w")
            tk.Label(frame, text=f"({i+1}ª de 3 versões)", 
                    font=('Arial', 9), fg="gray").pack(anchor="w")
            tk.Label(frame, text="Exemplo: 7.9.25.561", font=('Arial', 9), fg="gray").pack(anchor="w", pady=(0, 10))
            
            # Mostra versão anterior em campo copiável
            if versoes_antigas and i < len(versoes_antigas):
                tk.Label(frame, text="Versão anterior:", font=('Arial', 9)).pack(anchor="w")
                versao_text = tk.Text(frame, height=1, width=30, font=('Arial', 10))
                versao_text.insert("1.0", versoes_antigas[i])
                versao_text.config(state="normal")
                versao_text.pack(pady=(0, 10))
            
            # Campo de entrada
            tk.Label(frame, text=f"Versão para {sistemas[i]}:", font=('Arial', 9, 'bold')).pack(anchor="w")
            entry = tk.Entry(frame, font=('Arial', 11), width=35)
            entry.pack(pady=(0, 15))
            entry.focus()
            
            resultado = [None]
            
            def ok():
                resultado[0] = entry.get().strip()
                dialog.destroy()
            
            def cancelar():
                resultado[0] = None
                dialog.destroy()
            
            # Botões
            btn_frame = tk.Frame(frame)
            btn_frame.pack()
            tk.Button(btn_frame, text="OK", command=ok, width=10, bg="#4CAF50", fg="white").pack(side="left", padx=5)
            tk.Button(btn_frame, text="Cancelar", command=cancelar, width=10).pack(side="left", padx=5)
            
            dialog.bind('<Return>', lambda e: ok())
            dialog.bind('<Escape>', lambda e: cancelar())
            
            dialog.wait_window()
            
            if resultado[0]:
                versoes.append(resultado[0])
            else:
                break
    finally:
        root.destroy()
    
    return versoes

def analisar(df):
    """Identifica endpoints com versões desatualizadas do BitDefender."""
    
    # Valida se as colunas obrigatórias existem no relatório
    colunas_necessarias = ['Versão do Produto', 'Nome do Endpoint', 'IP']
    for coluna in colunas_necessarias:
        if coluna not in df.columns:
            return f"ERRO: A coluna obrigatória '{coluna}' não foi encontrada no relatório."
    
    # Carrega ou solicita versões mais recentes
    versoes_recentes = carregar_versoes()
    
    if not versoes_recentes:
        versoes_recentes = solicitar_versoes()
        if versoes_recentes:
            salvar_versoes(versoes_recentes)
    else:
        # Pergunta se quer atualizar as versões salvas
        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        root.update()
        
        try:
            # Formata mensagem mostrando todas as versões salvas
            versoes_formatadas = '\n'.join([f"   {i+1}. {v}" for i, v in enumerate(versoes_recentes)])
            atualizar = messagebox.askyesno(
                "Versões Salvas",
                f"Versões atuais:\n{versoes_formatadas}\n\nDeseja atualizar as versões?",
                parent=root
            )
        finally:
            root.destroy()
        
        if atualizar:
            # Passa versões antigas para mostrar no diálogo
            versoes_recentes = solicitar_versoes(versoes_antigas=versoes_recentes)
            if versoes_recentes:
                salvar_versoes(versoes_recentes)
    
    if not versoes_recentes:
        return "ERRO: Nenhuma versão foi informada."
    
    # Filtra endpoints que NÃO estão nas versões recentes
    endpoints_desatualizados = df[~df['Versão do Produto'].isin(versoes_recentes)].copy()
    # Exclui máquinas offline (não são problema real)
    if 'Status da Atualização' in df.columns:
        endpoints_desatualizados = endpoints_desatualizados[
            ~endpoints_desatualizados['Status da Atualização'].str.contains('Off-line por mais de 24h', na=False)
        ]
    # Exclui sistemas Linux (usam versão diferente)
    if 'Sistema Operacional' in df.columns:
        endpoints_desatualizados = endpoints_desatualizados[
            ~endpoints_desatualizados['Sistema Operacional'].str.contains('Linux', na=False, case=False)
        ]
    # Gera arquivo Excel com os resultados
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    import sys
    sys.path.append('scripts')
    from excel_helper import salvar_multiplas_abas
    
    # Cria abas: uma com todos, outra só com desatualizados
    dados_abas = {'Todos os Endpoints': df}
    
    if not endpoints_desatualizados.empty:
        dados_abas['Endpoints Desatualizados'] = endpoints_desatualizados
    
    arquivo_convertido = salvar_multiplas_abas(
        dados_abas,
        f"endpoints_antivirus_{timestamp}",
        "relatorios_gerados/endpoints_desatualizados"
    )
    
    if endpoints_desatualizados.empty:
        resultado_str = "✅ Todos os endpoints estão com versões atualizadas.\n\n"
        resultado_str += f"💾 ARQUIVO GERADO:\n"
        resultado_str += f"   • {arquivo_convertido}\n"
        resultado_str += f"     Aba: Todos os Endpoints\n"
        return resultado_str
    
    # Gera o relatório
    resultado_str = f"Versões consideradas atualizadas: {', '.join(versoes_recentes)}\n\n"
    resultado_str += f"🚨 Encontrados {len(endpoints_desatualizados)} endpoints com versões desatualizadas:\n\n"
    
    for i, (_, endpoint) in enumerate(endpoints_desatualizados.iterrows(), 1):
        nome = endpoint.get('Nome do Endpoint', 'N/A')
        ip = endpoint.get('IP', 'N/A')
        versao = endpoint.get('Versão do Produto', 'N/A')
        so = endpoint.get('Sistema Operacional', 'N/A')
        
        resultado_str += f"--- {i}: {nome} ---\n"
        resultado_str += f"  IP: {ip}\n"
        resultado_str += f"  Versão Atual: {versao}\n"
        if so != 'N/A':
            resultado_str += f"  SO: {so}\n"  # Mostra sistema operacional se disponível
        resultado_str += "\n"
    
    resultado_str += f"💾 ARQUIVO GERADO:\n"
    resultado_str += f"   • {arquivo_convertido}\n"
    resultado_str += f"     Abas: Todos os Endpoints, Endpoints Desatualizados\n"
    
    return resultado_str