# -*- coding: utf-8 -*-
# PLUGIN PARA O ANALISADOR GRÁFICO
# Finalidade: Analisa apps bloqueados e permite adicionar observações
# As observações são salvas e reutilizadas automaticamente

# --- CONTRATO DO PLUGIN (OBRIGATÓRIO) ---
NOME_ANALISE = "Análise de Aplicativos Bloqueados"
# -----------------------------------------

import pandas as pd
import os
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox
import json

def carregar_observacoes_apps():
    """Carrega observações salvas anteriormente do arquivo JSON."""
    try:
        if os.path.exists('config/observacoes_apps.json'):
            with open('config/observacoes_apps.json', 'r', encoding='utf-8') as f:
                return json.load(f)
    except:
        pass
    return {}

def salvar_observacoes_apps(observacoes):
    """Salva observações no arquivo JSON para reutilização futura."""
    try:
        os.makedirs('config', exist_ok=True)
        with open('config/observacoes_apps.json', 'w', encoding='utf-8') as f:
            json.dump(observacoes, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Erro ao salvar: {e}")

def solicitar_observacao_app(processo, caminho, observacao_existente="", risco_existente="", contador=None, total=None):
    """Abre janela para o usuário digitar observação sobre o app bloqueado."""
    try:
        root = tk.Toplevel()
    except tk.TclError:
        temp_root = tk.Tk()
        temp_root.withdraw()
        root = tk.Toplevel(temp_root)

    titulo = "Observação do App Bloqueado"
    if contador is not None and total is not None:
        titulo += f" ({contador}/{total})"
    root.title(titulo)
    root.geometry("900x550")
    root.resizable(True, True)
    root.grab_set()
    root.focus_force()
    
    resultado = ["", ""]
    janela_fechada = [False]
    main_frame = tk.Frame(root, padx=20, pady=20)
    main_frame.pack(fill="both", expand=True)
    
    # Exibe informações do app bloqueado
    tk.Label(main_frame, text="Processo:", font=("Arial", 10, "bold")).pack(anchor="w")
    processo_frame = tk.Frame(main_frame)
    processo_frame.pack(fill="x", pady=(5, 5))
    
    processo_text = tk.Text(processo_frame, height=2, wrap=tk.WORD, font=("Arial", 9), state="disabled")
    processo_text.config(state="normal")
    processo_text.insert("1.0", processo)
    processo_text.config(state="disabled")
    processo_text.pack(fill="x")
    
    def copiar_processo():
        root.clipboard_clear()
        root.clipboard_append(processo)
    
    tk.Button(processo_frame, text="📋 Copiar Processo", command=copiar_processo, font=("Arial", 8)).pack(pady=2)
    
    tk.Label(main_frame, text="Caminho:", font=("Arial", 10, "bold")).pack(anchor="w", pady=(10, 0))
    caminho_frame = tk.Frame(main_frame)
    caminho_frame.pack(fill="x", pady=(5, 15))
    
    caminho_text = tk.Text(caminho_frame, height=3, wrap=tk.WORD, font=("Arial", 9), state="disabled")
    caminho_text.config(state="normal")
    caminho_text.insert("1.0", caminho)
    caminho_text.config(state="disabled")
    caminho_text.pack(fill="x")
    
    def copiar_caminho():
        root.clipboard_clear()
        root.clipboard_append(caminho)
    
    tk.Button(caminho_frame, text="📋 Copiar Caminho", command=copiar_caminho, font=("Arial", 8)).pack(pady=2)
    
    # Seleção de Risco
    tk.Label(main_frame, text="Nível de Risco:", font=("Arial", 10, "bold")).pack(anchor="w", pady=(10, 0))
    
    risco_frame = tk.Frame(main_frame)
    risco_frame.pack(fill="x", pady=(5, 15))
    
    risco_var = tk.StringVar(value=risco_existente if risco_existente else "Moderado")
    
    tk.Radiobutton(risco_frame, text="Alto", variable=risco_var, value="Alto", font=("Arial", 9)).pack(side="left", padx=(0, 20))
    tk.Radiobutton(risco_frame, text="Moderado", variable=risco_var, value="Moderado", font=("Arial", 9)).pack(side="left", padx=(0, 20))
    tk.Radiobutton(risco_frame, text="Baixo", variable=risco_var, value="Baixo", font=("Arial", 9)).pack(side="left")
    
    tk.Label(main_frame, text="Digite a observação para este aplicativo:", font=("Arial", 10, "bold")).pack(anchor="w")
    
    obs_text = tk.Text(main_frame, height=8, wrap=tk.WORD, font=("Arial", 9))
    if observacao_existente:
        obs_text.insert("1.0", observacao_existente)
    obs_text.pack(fill="both", expand=True, pady=(5, 15))
    obs_text.focus()
    
    # Botões de ação
    button_frame = tk.Frame(main_frame)
    button_frame.pack(fill="x")
    
    def fechar_janela():
        if not janela_fechada[0]:
            janela_fechada[0] = True
            root.grab_release()
            root.destroy()
    
    def salvar():
        if not janela_fechada[0]:
            resultado[0] = obs_text.get("1.0", tk.END).strip()
            resultado[1] = risco_var.get()
            fechar_janela()
    
    def cancelar():
        if not janela_fechada[0]:
            resultado[0] = observacao_existente
            resultado[1] = risco_existente
            fechar_janela()
    
    def colar_texto():
        try:
            texto_clipboard = root.clipboard_get()
            obs_text.insert(tk.INSERT, texto_clipboard)
        except:
            pass
    
    root.protocol("WM_DELETE_WINDOW", cancelar)
    
    tk.Button(button_frame, text="📋 Colar", command=colar_texto, font=("Arial", 10)).pack(side="left")
    tk.Button(button_frame, text="Salvar", command=salvar, bg="#4CAF50", fg="white", font=("Arial", 10, "bold")).pack(side="right", padx=(10, 0))
    tk.Button(button_frame, text="Cancelar", command=cancelar, bg="#f44336", fg="white", font=("Arial", 10)).pack(side="right")
    
    # Centraliza janela na tela
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (900 // 2)
    y = (root.winfo_screenheight() // 2) - (550 // 2)
    root.geometry(f"900x550+{x}+{y}")
    
    root.wait_window()
    
    try:
        if 'temp_root' in locals():
            temp_root.destroy()
    except tk.TclError:
        pass
    
    return resultado[0], resultado[1]

def analisar(df):
    """Processa relatório de apps bloqueados e solicita observações."""
    try:
        root = tk.Tk()
        root.withdraw()
        
        # Pergunta se usuário quer adicionar observações
        observacoes = messagebox.askyesno(
            "Adicionar Observações",
            "Deseja adicionar observações aos apps bloqueados?"
        )
        
        root.destroy()
        
        if not observacoes:
            return "❌ Operação cancelada."
        
        resultado = "✅ ANÁLISE DE APPS BLOQUEADOS\n"
        resultado += "="*50 + "\n\n"
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        os.makedirs("relatorios_gerados/apps_observacoes", exist_ok=True)
        
        # Define colunas do relatório BitDefender
        coluna_processo = 'Processo'
        coluna_caminho = 'Caminho'
        
        if coluna_processo not in df.columns:
            return "❌ Coluna 'Processo' não encontrada no relatório."
        
        if coluna_caminho not in df.columns:
            return "❌ Coluna 'Caminho' não encontrada no relatório."
        
        # Carrega observações já salvas anteriormente
        observacoes_salvas = carregar_observacoes_apps()
        df_resultado = df.copy()
        df_resultado['Observação'] = ""  # Adiciona coluna para observações
        df_resultado['Risco'] = ""  # Adiciona coluna para risco

        resultado += "📝 Processando TODOS os apps bloqueados...\n\n"

        # Identifica apps únicos (mesmo app pode ter vários bloqueios)
        apps_unicos = df[[coluna_processo, coluna_caminho]].drop_duplicates()
        apps_processados = 0

        # Calcula apenas os apps que precisarão de janela (sem observação salva)
        apps_sem_observacao = [
            f"{str(r[coluna_processo]).strip()}|{str(r[coluna_caminho]).strip()}"
            for _, r in apps_unicos.iterrows()
            if f"{str(r[coluna_processo]).strip()}|{str(r[coluna_caminho]).strip()}" not in observacoes_salvas
        ]
        total_janelas = len(apps_sem_observacao)
        contador_janela = 0

        for _, row in apps_unicos.iterrows():
            processo = str(row[coluna_processo]).strip() if pd.notna(row[coluna_processo]) else ""
            caminho = str(row[coluna_caminho]).strip() if pd.notna(row[coluna_caminho]) else ""

            if not processo and not caminho:
                continue

            chave_app = f"{processo}|{caminho}"

            if chave_app in observacoes_salvas:
                observacao = observacoes_salvas[chave_app].get('observacao', '') if isinstance(observacoes_salvas[chave_app], dict) else observacoes_salvas[chave_app]
                risco = observacoes_salvas[chave_app].get('risco', 'Moderado') if isinstance(observacoes_salvas[chave_app], dict) else 'Moderado'
            else:
                contador_janela += 1
                observacao, risco = solicitar_observacao_app(processo, caminho, contador=contador_janela, total=total_janelas)
                if observacao or risco:
                    observacoes_salvas[chave_app] = {'observacao': observacao, 'risco': risco}
                    salvar_observacoes_apps(observacoes_salvas)

            mask = (df_resultado[coluna_processo] == row[coluna_processo]) & (df_resultado[coluna_caminho] == row[coluna_caminho])
            df_resultado.loc[mask, 'Observação'] = observacao
            df_resultado.loc[mask, 'Risco'] = risco
            apps_processados += 1
        
        # Remove coluna desnecessária
        if 'Ação' in df_resultado.columns:
            df_resultado = df_resultado.drop('Ação', axis=1)
        
        # Formata e ordena por data
        if 'Ultimo Bloqueio' in df_resultado.columns:
            df_resultado['Data_Sort'] = pd.to_datetime(df_resultado['Ultimo Bloqueio'], errors='coerce', dayfirst=True)
            df_resultado['Data'] = df_resultado['Data_Sort'].dt.strftime('%d/%m/%Y')
            df_resultado = df_resultado.sort_values('Data_Sort', ascending=True, na_position='last')
            df_resultado = df_resultado.drop('Data_Sort', axis=1)
        else:
            df_resultado['Data'] = ''
        
        # Reordena colunas: Data, Risco e Observação por último
        colunas = list(df_resultado.columns)
        colunas.remove('Data')
        colunas.remove('Risco')
        colunas.remove('Observação')
        colunas.extend(['Data', 'Risco', 'Observação'])
        df_resultado = df_resultado[colunas]
        import sys
        sys.path.append('scripts')
        from excel_helper import salvar_multiplas_abas
        
        dados_abas = {'Todos os Bloqueios': df_resultado}
        
        arquivo_obs = salvar_multiplas_abas(
            dados_abas,
            f"apps_todos_bloqueios_{timestamp}",
            "relatorios_gerados/apps_observacoes"
        )
        
        resultado += f"✅ Arquivo gerado: {arquivo_obs}\n"
        resultado += f"     Aba: Todos os Bloqueios\n"
        resultado += f"✅ Total de bloqueios no relatório: {len(df_resultado)}\n"
        resultado += f"✅ Apps únicos processados: {apps_processados}\n"
        resultado += f"✅ Novas observações inseridas: {contador_janela} de {total_janelas}\n"
        resultado += f"✅ Observações salvas: {len([obs for obs in observacoes_salvas.values() if obs])}\n\n"
        
        resultado += "📊 RESUMO:\n"
        resultado += f"   • Coluna processo: {coluna_processo}\n"
        resultado += f"   • Coluna caminho: {coluna_caminho}\n"
        resultado += f"   • Data/hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n\n"
        
        resultado += "💡 PRÓXIMOS PASSOS:\n"
        resultado += "   • Use o arquivo gerado para análises específicas\n"
        resultado += "   • As observações ficam salvas para reutilização\n"
        resultado += "   • Analise os apps mais bloqueados\n"
        
        return resultado
        
    except FileNotFoundError as e:
        return f"❌ ERRO: Arquivo não encontrado - {str(e)}"
    except pd.errors.EmptyDataError:
        return "❌ ERRO: Arquivo CSV vazio ou inválido"
    except KeyError as e:
        return f"❌ ERRO: Coluna não encontrada - {str(e)}"
    except Exception as e:
        return f"❌ ERRO INESPERADO: {str(e)}"