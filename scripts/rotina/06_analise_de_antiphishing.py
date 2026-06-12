# -*- coding: utf-8 -*-
# PLUGIN PARA O ANALISADOR GRÁFICO
# Finalidade: Análise Completa de Antiphishing - Separação + Observações

# --- CONTRATO DO PLUGIN (OBRIGATÓRIO) ---
NOME_ANALISE = "Análise de Antiphishing"
# -----------------------------------------

import pandas as pd
import os
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox
import json

def carregar_observacoes_antiphishing():
    """Carrega observações salvas do arquivo."""
    try:
        if os.path.exists('config/observacoes_antiphishing.json'):
            with open('config/observacoes_antiphishing.json', 'r', encoding='utf-8') as f:
                return json.load(f)
    except:
        pass
    return {}

def salvar_observacoes_antiphishing(observacoes):
    """Salva observações no arquivo."""
    try:
        with open('config/observacoes_antiphishing.json', 'w', encoding='utf-8') as f:
            json.dump(observacoes, f, ensure_ascii=False, indent=2)
    except:
        pass

def solicitar_observacao_antiphishing(url, observacao_existente="", risco_existente="", contador=None, total=None):
    """Solicita observação para uma URL de phishing com interface melhorada."""
    try:
        root = tk.Toplevel()
    except tk.TclError:
        temp_root = tk.Tk()
        temp_root.withdraw()
        root = tk.Toplevel(temp_root)

    titulo = "Observação do Site de Phishing"
    if contador is not None and total is not None:
        titulo += f" ({contador}/{total})"
    root.title(titulo)
    root.geometry("800x450")
    root.resizable(True, True)
    root.grab_set()
    root.focus_force()
    
    resultado = ["", ""]
    janela_fechada = [False]
    
    # Frame principal
    main_frame = tk.Frame(root, padx=20, pady=20)
    main_frame.pack(fill="both", expand=True)
    
    # Label da URL (selecionável)
    tk.Label(main_frame, text="URL de Phishing:", font=("Arial", 10, "bold")).pack(anchor="w")
    
    url_frame = tk.Frame(main_frame)
    url_frame.pack(fill="x", pady=(5, 10))
    
    url_text = tk.Text(url_frame, height=3, wrap=tk.WORD, font=("Arial", 9), state="disabled")
    url_text.config(state="normal")
    url_text.insert("1.0", url)
    url_text.config(state="disabled")
    url_text.pack(fill="x")
    
    def copiar_url():
        root.clipboard_clear()
        root.clipboard_append(url)
    
    tk.Button(url_frame, text="📋 Copiar URL", command=copiar_url, font=("Arial", 8)).pack(pady=2)
    
    # Seleção de Risco
    tk.Label(main_frame, text="Nível de Risco:", font=("Arial", 10, "bold")).pack(anchor="w", pady=(10, 0))
    
    risco_frame = tk.Frame(main_frame)
    risco_frame.pack(fill="x", pady=(5, 15))
    
    risco_var = tk.StringVar(value=risco_existente if risco_existente else "Alto")
    
    tk.Radiobutton(risco_frame, text="Alto", variable=risco_var, value="Alto", font=("Arial", 9)).pack(side="left", padx=(0, 20))
    tk.Radiobutton(risco_frame, text="Moderado", variable=risco_var, value="Moderado", font=("Arial", 9)).pack(side="left", padx=(0, 20))
    tk.Radiobutton(risco_frame, text="Baixo", variable=risco_var, value="Baixo", font=("Arial", 9)).pack(side="left")
    
    # Campo de observação
    tk.Label(main_frame, text="Digite a observação para este site de phishing:", font=("Arial", 10, "bold")).pack(anchor="w", pady=(5, 0))
    
    obs_text = tk.Text(main_frame, height=8, wrap=tk.WORD, font=("Arial", 9))
    if observacao_existente:
        obs_text.insert("1.0", observacao_existente)
    obs_text.pack(fill="both", expand=True, pady=(5, 15))
    obs_text.focus()
    
    # Botões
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
    
    # Centraliza a janela
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (800 // 2)
    y = (root.winfo_screenheight() // 2) - (450 // 2)
    root.geometry(f"800x450+{x}+{y}")
    
    root.wait_window()
    
    try:
        if 'temp_root' in locals():
            temp_root.destroy()
    except:
        pass
    
    return resultado[0], resultado[1]

def separar_secoes_antiphishing(arquivo_original):
    """Separa as seções do relatório de antiphishing."""
    try:
        with open(arquivo_original, 'r', encoding='utf-8-sig') as f:
            conteudo = f.read()
        
        # Procura pelas ocorrências de "Nome do Endpoint"
        linhas = conteudo.split('\n')
        ocorrencias = []
        for i, linha in enumerate(linhas):
            if "Nome do Endpoint" in linha:
                ocorrencias.append(i)
        
        if len(ocorrencias) < 2:
            return None, None, "Não foi possível identificar duas seções distintas."
        
        linha_separacao = ocorrencias[1]
        secao1_linhas = linhas[:linha_separacao]
        secao2_linhas = linhas[linha_separacao:]
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Salva seções temporárias em diretório seguro
        temp_dir = "temp"
        os.makedirs(temp_dir, exist_ok=True)
        arquivo1 = os.path.join(temp_dir, f"temp_secao1_{timestamp}.csv")
        arquivo2 = os.path.join(temp_dir, f"temp_secao2_{timestamp}.csv")
        
        with open(arquivo1, 'w', encoding='utf-8-sig', newline='') as f:
            f.write('\n'.join(secao1_linhas))
        
        with open(arquivo2, 'w', encoding='utf-8-sig', newline='') as f:
            f.write('\n'.join(secao2_linhas))
        
        return arquivo1, arquivo2, None
        
    except (IOError, OSError) as e:
        return None, None, f"Erro de arquivo: {str(e)}"
    except Exception as e:
        return None, None, f"Erro inesperado: {str(e)}"

def analisar(df):
    """
    Análise completa de antiphishing: separa seções e permite adicionar observações.
    """
    
    try:
        # Solicita o arquivo original
        root = tk.Tk()
        root.withdraw()
        
        arquivo_original = filedialog.askopenfilename(
            title="Selecione o arquivo CSV original de antiphishing",
            filetypes=[("Arquivos CSV", "*.csv"), ("Todos os arquivos", "*.*")]
        )
        
        if not arquivo_original:
            root.destroy()
            return "❌ Operação cancelada."
        
        # Pergunta se quer separar seções
        separar = messagebox.askyesno(
            "Separar Seções",
            "Deseja separar as seções de detecções em arquivos distintos?"
        )
        
        # Pergunta se quer adicionar observações
        observacoes = messagebox.askyesno(
            "Adicionar Observações",
            "Deseja adicionar observações às URLs de phishing detectadas?"
        )
        
        root.destroy()
        
        if not separar and not observacoes:
            return "❌ Nenhuma operação selecionada."
        
        resultado = "✅ ANÁLISE COMPLETA DE ANTIPHISHING\n"
        resultado += "="*50 + "\n\n"
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        arquivos_gerados = []
        
        # Cria pastas organizacionais
        os.makedirs("relatorios_gerados/secoes_separadas", exist_ok=True)
        os.makedirs("relatorios_gerados/antiphishing_observacoes", exist_ok=True)
        
        # Prepara dados para arquivo único
        import sys
        sys.path.append('scripts')
        from excel_helper import salvar_multiplas_abas
        
        dados_abas = {}
        df1, df2 = None, None
        
        # 1. SEPARAÇÃO DE SEÇÕES
        if separar:
            resultado += "📁 SEPARAÇÃO DE SEÇÕES:\n"
            
            arquivo1, arquivo2, erro = separar_secoes_antiphishing(arquivo_original)
            
            if erro:
                resultado += f"❌ Erro na separação: {erro}\n\n"
            else:
                try:
                    df1 = pd.read_csv(arquivo1, encoding='utf-8-sig', on_bad_lines='skip')
                    df2 = pd.read_csv(arquivo2, encoding='utf-8-sig', on_bad_lines='skip')
                    
                    # Ordena seção 1 por número de sites detectados (se coluna existir)
                    if 'Sites detectados' in df1.columns:
                        df1['Sites detectados'] = pd.to_numeric(df1['Sites detectados'], errors='coerce')
                        df1 = df1.sort_values(by='Sites detectados', ascending=True, na_position='last')
                    
                    # Adiciona às abas
                    dados_abas['Resumo Endpoints'] = df1
                    dados_abas['Detalhes Antiphishing'] = df2
                    
                    # Remove temporários com segurança
                    try:
                        if os.path.exists(arquivo1):
                            os.remove(arquivo1)
                        if os.path.exists(arquivo2):
                            os.remove(arquivo2)
                    except OSError:
                        pass  # Ignora erros de remoção de arquivos temporários
                    
                    resultado += f"   ✅ Seções separadas: Resumo Endpoints ({len(df1)}), Detalhes Antiphishing ({len(df2)})\n\n"
                    
                    # Define qual seção usar para observações
                    if observacoes:
                        df_observacoes = df2  # Seção 2 tem as URLs
                    
                except pd.errors.EmptyDataError:
                    resultado += "❌ Erro na conversão: Arquivo CSV vazio\n\n"
                except UnicodeDecodeError:
                    resultado += "❌ Erro na conversão: Problema de codificação do arquivo\n\n"
                except Exception as e:
                    resultado += f"❌ Erro na conversão: {str(e)}\n\n"
        
        # 2. ADIÇÃO DE OBSERVAÇÕES
        if observacoes:
            resultado += "📝 ADIÇÃO DE OBSERVAÇÕES:\n"
            
            # Define o DataFrame para observações
            if separar and 'df2' in locals():
                df_observacoes = df2
            else:
                df_observacoes = df
            
            if 'Url' in df_observacoes.columns:
                observacoes_salvas = carregar_observacoes_antiphishing()
                df_resultado = df_observacoes.copy()  # Usa TODOS os dados
                df_resultado['Observação'] = ""
                df_resultado['Risco'] = ""
                
                resultado += "📝 Processando TODAS as URLs de phishing...\n\n"
                
                # Processa observações para TODAS as URLs únicas
                urls_unicas = df_observacoes['Url'].dropna().unique()
                urls_processadas = 0

                # Calcula apenas as URLs que precisarão de janela (sem observação salva)
                urls_sem_observacao = [str(u).strip() for u in urls_unicas if str(u).strip() and u not in observacoes_salvas]
                total_janelas = len(urls_sem_observacao)
                contador_janela = 0

                for url in urls_unicas:
                    if pd.isna(url) or str(url).strip() == "":
                        continue

                    url_str = str(url).strip()

                    if url_str in observacoes_salvas:
                        observacao = observacoes_salvas[url_str].get('observacao', '') if isinstance(observacoes_salvas[url_str], dict) else observacoes_salvas[url_str]
                        risco = observacoes_salvas[url_str].get('risco', 'Alto') if isinstance(observacoes_salvas[url_str], dict) else 'Alto'
                    else:
                        contador_janela += 1
                        observacao, risco = solicitar_observacao_antiphishing(url_str, contador=contador_janela, total=total_janelas)
                        if observacao or risco:
                            observacoes_salvas[url_str] = {'observacao': observacao, 'risco': risco}
                            salvar_observacoes_antiphishing(observacoes_salvas)

                    # Aplica observação e risco a todas as ocorrências desta URL
                    mask = df_resultado['Url'] == url
                    df_resultado.loc[mask, 'Observação'] = observacao
                    df_resultado.loc[mask, 'Risco'] = risco
                    urls_processadas += 1

                # Converte e formata a data
                if 'Última detecção' in df_resultado.columns:
                    df_resultado['Data_Sort'] = pd.to_datetime(df_resultado['Última detecção'], errors='coerce', dayfirst=True)
                    df_resultado['Data'] = df_resultado['Data_Sort'].dt.strftime('%d/%m/%Y')
                    df_resultado = df_resultado.sort_values('Data_Sort', ascending=True, na_position='last')
                    df_resultado = df_resultado.drop('Data_Sort', axis=1)
                else:
                    df_resultado['Data'] = ''

                # Reordena colunas para colocar Data, Risco e Observação no final
                colunas = list(df_resultado.columns)
                colunas.remove('Data')
                colunas.remove('Risco')
                colunas.remove('Observação')
                colunas.extend(['Data', 'Risco', 'Observação'])
                df_resultado = df_resultado[colunas]

                # Adiciona às abas do arquivo único
                dados_abas['Todas as Detecções'] = df_resultado

                resultado += f"   ✅ Observações processadas para aba: Todas as Detecções\n"
                resultado += f"   ✅ Total de detecções no relatório: {len(df_resultado)}\n"
                resultado += f"   ✅ URLs únicas processadas: {urls_processadas}\n"
                resultado += f"   ✅ Novas observações inseridas: {contador_janela} de {total_janelas}\n"
                resultado += f"   ✅ Observações salvas: {len([obs for obs in observacoes_salvas.values() if obs])}\n\n"
            else:
                resultado += "❌ Coluna 'Url' não encontrada.\n\n"
        
        # GERA ARQUIVO ÚNICO COM TODAS AS ABAS
        if dados_abas:
            arquivo_final = salvar_multiplas_abas(
                dados_abas,
                f"antiphishing_completo_{timestamp}",
                "relatorios_gerados"
            )
            arquivos_gerados = [arquivo_final]
        
        # 3. RESUMO FINAL
        resultado += "📊 RESUMO FINAL:\n"
        resultado += f"   • Arquivo original: {os.path.basename(arquivo_original)}\n"
        if arquivos_gerados:
            resultado += f"   • Arquivo gerado: {arquivos_gerados[0]}\n"
            resultado += f"     Abas: {', '.join(dados_abas.keys())}\n"
        resultado += f"   • Data/hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n\n"
        
        resultado += "💡 PRÓXIMOS PASSOS:\n"
        resultado += "   • Use os arquivos gerados para análises específicas\n"
        resultado += "   • As observações ficam salvas para reutilização\n"
        resultado += "   • Seção 1: análises quantitativas por endpoint\n"
        resultado += "   • Seção 2: análises detalhadas de detecções\n"
        
        return resultado
        
    except FileNotFoundError as e:
        return f"❌ ERRO: Arquivo não encontrado - {str(e)}"
    except PermissionError as e:
        return f"❌ ERRO: Sem permissão para acessar arquivo - {str(e)}"
    except pd.errors.EmptyDataError:
        return "❌ ERRO: Arquivo CSV vazio ou inválido"
    except Exception as e:
        return f"❌ ERRO INESPERADO: {str(e)}"