# -*- coding: utf-8 -*-
# PLUGIN PARA O ANALISADOR GRÁFICO
# Finalidade: Análise completa de URLs - Separação + Observações

# --- CONTRATO DO PLUGIN (OBRIGATÓRIO) ---
NOME_ANALISE = "Análise de Sites Bloqueados"
# -----------------------------------------

import pandas as pd
import os
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, simpledialog, messagebox
import json

def carregar_observacoes():
    """Carrega observações salvas do arquivo."""
    try:
        if os.path.exists('config/observacoes_urls.json'):
            with open('config/observacoes_urls.json', 'r', encoding='utf-8') as f:
                return json.load(f)
    except:
        pass
    return {}

def salvar_observacoes(observacoes):
    """Salva observações no arquivo."""
    try:
        with open('config/observacoes_urls.json', 'w', encoding='utf-8') as f:
            json.dump(observacoes, f, ensure_ascii=False, indent=2)
    except:
        pass

def solicitar_observacao(url, observacao_existente="", risco_existente="", contador=None, total=None):
    """Solicita observação para uma URL com interface melhorada."""
    try:
        root = tk.Toplevel()
    except tk.TclError:
        temp_root = tk.Tk()
        temp_root.withdraw()
        root = tk.Toplevel(temp_root)

    titulo = "Observação da URL"
    if contador is not None and total is not None:
        titulo += f" ({contador}/{total})"
    root.title(titulo)
    root.geometry("800x450")
    root.resizable(True, True)
    root.grab_set()  # Torna a janela modal
    root.focus_force()  # Força o foco na janela
    
    # Variável para armazenar o resultado
    resultado = ["", ""]
    janela_fechada = [False]
    
    # Frame principal
    main_frame = tk.Frame(root, padx=20, pady=20)
    main_frame.pack(fill="both", expand=True)
    
    # Label da URL (selecionável)
    tk.Label(main_frame, text="URL:", font=("Arial", 10, "bold")).pack(anchor="w")
    
    url_frame = tk.Frame(main_frame)
    url_frame.pack(fill="x", pady=(5, 10))
    
    url_text = tk.Text(url_frame, height=3, wrap=tk.WORD, font=("Arial", 9), state="disabled")
    url_text.config(state="normal")
    url_text.insert("1.0", url)
    url_text.config(state="disabled")  # Somente leitura
    url_text.pack(fill="x")
    
    def copiar_url():
        root.clipboard_clear()
        root.clipboard_append(url)
    
    tk.Button(url_frame, text="📋 Copiar URL", command=copiar_url, font=("Arial", 8)).pack(pady=2)
    
    # Seleção de Risco
    tk.Label(main_frame, text="Nível de Risco:", font=("Arial", 10, "bold")).pack(anchor="w", pady=(10, 0))
    
    risco_frame = tk.Frame(main_frame)
    risco_frame.pack(fill="x", pady=(5, 15))
    
    risco_var = tk.StringVar(value=risco_existente if risco_existente else "Moderado")
    
    tk.Radiobutton(risco_frame, text="Alto", variable=risco_var, value="Alto", font=("Arial", 9)).pack(side="left", padx=(0, 20))
    tk.Radiobutton(risco_frame, text="Moderado", variable=risco_var, value="Moderado", font=("Arial", 9)).pack(side="left", padx=(0, 20))
    tk.Radiobutton(risco_frame, text="Baixo", variable=risco_var, value="Baixo", font=("Arial", 9)).pack(side="left")
    
    # Campo de observação
    tk.Label(main_frame, text="Digite a observação para este site:", font=("Arial", 10, "bold")).pack(anchor="w", pady=(5, 0))
    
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
    
    # Protocolo para fechar janela
    root.protocol("WM_DELETE_WINDOW", cancelar)
    
    tk.Button(button_frame, text="📋 Colar", command=colar_texto, font=("Arial", 10)).pack(side="left")
    tk.Button(button_frame, text="Salvar", command=salvar, bg="#4CAF50", fg="white", font=("Arial", 10, "bold")).pack(side="right", padx=(10, 0))
    tk.Button(button_frame, text="Cancelar", command=cancelar, bg="#f44336", fg="white", font=("Arial", 10)).pack(side="right")
    
    # Centraliza a janela
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (800 // 2)
    y = (root.winfo_screenheight() // 2) - (450 // 2)
    root.geometry(f"800x450+{x}+{y}")
    
    # Aguarda a janela ser fechada
    root.wait_window()
    
    # Limpa referência da janela temporária se foi criada
    try:
        if 'temp_root' in locals():
            temp_root.destroy()
    except:
        pass
    
    return resultado[0], resultado[1]

def separar_secoes(arquivo_original):
    """Separa as seções do relatório."""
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
    Análise completa de URLs: separa seções e permite adicionar observações.
    """
    
    try:
        # Solicita o arquivo original
        root = tk.Tk()
        root.withdraw()
        
        arquivo_original = filedialog.askopenfilename(
            title="Selecione o arquivo CSV original",
            filetypes=[("Arquivos CSV", "*.csv"), ("Todos os arquivos", "*.*")]
        )
        
        if not arquivo_original:
            root.destroy()
            return "❌ Operação cancelada."
        
        # Pergunta se quer separar seções
        separar = messagebox.askyesno(
            "Separar Seções",
            "Deseja separar as seções de bloqueios em arquivos distintos?"
        )
        
        # Pergunta se quer adicionar observações
        observacoes = messagebox.askyesno(
            "Adicionar Observações",
            "Deseja adicionar observações às URLs bloqueadas?"
        )
        
        root.destroy()
        
        if not separar and not observacoes:
            return "❌ Nenhuma operação selecionada."
        
        resultado = "✅ ANÁLISE COMPLETA DE URLs\n"
        resultado += "="*50 + "\n\n"
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        arquivos_gerados = []
        
        # Cria pastas organizacionais
        os.makedirs("relatorios_gerados/secoes_separadas", exist_ok=True)
        os.makedirs("relatorios_gerados/urls_observacoes", exist_ok=True)
        
        # Prepara dados para arquivo único
        import sys
        sys.path.append('scripts')
        from excel_helper import salvar_multiplas_abas
        
        dados_abas = {}
        df1, df2 = None, None
        
        # 1. SEPARAÇÃO DE SEÇÕES
        if separar:
            resultado += "📁 SEPARAÇÃO DE SEÇÕES:\n"
            
            arquivo1, arquivo2, erro = separar_secoes(arquivo_original)
            
            if erro:
                resultado += f"❌ Erro na separação: {erro}\n\n"
            else:
                try:
                    # Converte para DataFrames
                    df1 = pd.read_csv(arquivo1, encoding='utf-8-sig', on_bad_lines='skip')
                    df2 = pd.read_csv(arquivo2, encoding='utf-8-sig', on_bad_lines='skip')
                    
                    # Ordena seção 1 por "Sites bloqueados/alertados" em ordem crescente
                    if 'Sites bloqueados/alertados' in df1.columns:
                        df1['Sites bloqueados/alertados'] = pd.to_numeric(df1['Sites bloqueados/alertados'], errors='coerce')
                        df1 = df1.sort_values(by='Sites bloqueados/alertados', ascending=True, na_position='last')
                    else:
                        # Fallback para outras colunas de bloqueios
                        colunas_bloqueios = [col for col in df1.columns if any(keyword in col.lower() for keyword in ['bloqueios', 'tentativas', 'count', 'sites'])]
                        if colunas_bloqueios:
                            coluna_ordenacao = colunas_bloqueios[0]
                            df1[coluna_ordenacao] = pd.to_numeric(df1[coluna_ordenacao], errors='coerce')
                            df1 = df1.sort_values(by=coluna_ordenacao, ascending=True, na_position='last')
                    
                    # Adiciona às abas
                    dados_abas['Resumo Endpoints'] = df1
                    dados_abas['Detalhes Bloqueios'] = df2
                    
                    # Remove temporários com segurança
                    try:
                        if os.path.exists(arquivo1):
                            os.remove(arquivo1)
                        if os.path.exists(arquivo2):
                            os.remove(arquivo2)
                    except OSError:
                        pass  # Ignora erros de remoção de arquivos temporários
                    
                    resultado += f"   ✅ Seções separadas: Resumo Endpoints ({len(df1)}), Detalhes Bloqueios ({len(df2)})\n\n"
                    
                    # Define qual seção usar para observações
                    if observacoes:
                        df_observacoes = df2  # Seção 2 tem as URLs
                        coluna_url = 'URL'
                    
                except Exception as e:
                    resultado += f"❌ Erro na conversão: {e}\n\n"
        
        # 2. ADIÇÃO DE OBSERVAÇÕES
        if observacoes:
            resultado += "📝 ADIÇÃO DE OBSERVAÇÕES:\n"
            
            # Define o DataFrame para observações
            if separar and 'df2' in locals():
                # Se separou com sucesso, usa a seção 2 (URLs)
                df_observacoes = df2
                coluna_url = 'URL'
            else:
                # Se não separou, usa o DataFrame original
                df_observacoes = df
                # Procura coluna de URL
                colunas_url = [col for col in df.columns if any(keyword in col.lower() for keyword in ['url', 'site', 'link', 'web', 'http'])]
                if not colunas_url:
                    resultado += "❌ Nenhuma coluna de URL encontrada.\n\n"
                    return resultado
                coluna_url = colunas_url[0]
            
            if coluna_url in df_observacoes.columns:
                # Verifica se a coluna Tentativas existe
                if 'Tentativas' in df_observacoes.columns:
                    # Carrega configuração de mínimo de tentativas
                    try:
                        import sys
                        sys.path.append('.')
                        from config_helper import get_config
                        config = get_config()
                        min_tentativas = config['min_tentativas_urls']
                    except:
                        min_tentativas = 30  # Valor padrão
                    
                    # Filtra apenas bloqueios com tentativas >= configuração
                    df_observacoes['Tentativas'] = pd.to_numeric(df_observacoes['Tentativas'], errors='coerce')
                    df_filtrado = df_observacoes[df_observacoes['Tentativas'] >= min_tentativas].copy()
                else:
                    # Se não tem coluna Tentativas, usa todos os registros
                    df_filtrado = df_observacoes.copy()
                    resultado += "   ⚠️ Coluna 'Tentativas' não encontrada. Processando todas as URLs.\n"
                
                if len(df_filtrado) == 0:
                    if 'Tentativas' in df_observacoes.columns:
                        resultado += f"❌ Nenhum bloqueio com {min_tentativas}+ tentativas encontrado.\n\n"
                    else:
                        resultado += "❌ Nenhum bloqueio encontrado para processar.\n\n"
                else:
                    observacoes_salvas = carregar_observacoes()
                    df_resultado = df_filtrado.copy()
                    df_resultado['Observação'] = ""
                    df_resultado['Risco'] = ""
                    
                    urls_unicas = df_filtrado[coluna_url].dropna().unique()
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
                            risco = observacoes_salvas[url_str].get('risco', 'Moderado') if isinstance(observacoes_salvas[url_str], dict) else 'Moderado'
                        else:
                            contador_janela += 1
                            observacao, risco = solicitar_observacao(url_str, contador=contador_janela, total=total_janelas)
                            if observacao or risco:
                                observacoes_salvas[url_str] = {'observacao': observacao, 'risco': risco}
                                salvar_observacoes(observacoes_salvas)

                        mask = df_filtrado[coluna_url] == url
                        df_resultado.loc[mask, 'Observação'] = observacao
                        df_resultado.loc[mask, 'Risco'] = risco
                        urls_processadas += 1

                    # Remove coluna Ação
                    if 'Ação' in df_resultado.columns:
                        df_resultado = df_resultado.drop('Ação', axis=1)

                    # Adiciona coluna Data com data atual no formato dd/mm/aaaa
                    data_atual = datetime.now().strftime('%d/%m/%Y')
                    df_resultado['Data'] = data_atual

                    # Reordena colunas para colocar Data, Risco e Observação no final
                    colunas = list(df_resultado.columns)
                    colunas.remove('Data')
                    colunas.remove('Risco')
                    colunas.remove('Observação')
                    colunas.extend(['Data', 'Risco', 'Observação'])
                    df_resultado = df_resultado[colunas]

                    # Ordena por data (da mais antiga para mais recente)
                    if 'Última detecção' in df_resultado.columns:
                        df_resultado['Data_Sort'] = pd.to_datetime(df_resultado['Última detecção'], errors='coerce', dayfirst=True)
                        df_resultado = df_resultado.sort_values('Data_Sort', ascending=True, na_position='last')
                        df_resultado = df_resultado.drop('Data_Sort', axis=1)

                    # Adiciona às abas do arquivo único
                    dados_abas[f'URLs {min_tentativas}+ Tentativas'] = df_resultado

                    resultado += f"   ✅ Observações processadas para aba: URLs {min_tentativas}+ Tentativas\n"
                    if 'Tentativas' in df_observacoes.columns:
                        resultado += f"   ✅ Bloqueios {min_tentativas}+ tentativas: {len(df_filtrado)}\n"
                    else:
                        resultado += f"   ✅ Total de bloqueios processados: {len(df_filtrado)}\n"
                    resultado += f"   ✅ URLs processadas: {urls_processadas}\n"
                    resultado += f"   ✅ Novas observações inseridas: {contador_janela} de {total_janelas}\n"
                    resultado += f"   ✅ Observações salvas: {len([obs for obs in observacoes_salvas.values() if obs])}\n\n"
            else:
                resultado += f"❌ Coluna '{coluna_url}' não encontrada.\n\n"
        
        # GERA ARQUIVO ÚNICO COM TODAS AS ABAS
        if dados_abas:
            arquivo_final = salvar_multiplas_abas(
                dados_abas,
                f"sites_bloqueados_completo_{timestamp}",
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
        resultado += "   • Seção 2: análises detalhadas de bloqueios\n"
        
        return resultado
        
    except FileNotFoundError as e:
        return f"❌ ERRO: Arquivo não encontrado - {str(e)}"
    except pd.errors.EmptyDataError:
        return "❌ ERRO: Arquivo CSV vazio ou inválido"
    except KeyError as e:
        return f"❌ ERRO: Coluna não encontrada - {str(e)}"
    except Exception as e:
        return f"❌ ERRO INESPERADO: {str(e)}"