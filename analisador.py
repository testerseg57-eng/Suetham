import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox, ttk
import pandas as pd
import os
import glob
import importlib.util
import subprocess
import platform
from scripts.logger import registrar_erro, registrar_info, registrar_aviso



class App:
    def __init__(self, root):
        self.root = root
        
        # Configurações padrão
        self.config = {
            'largura': 1000,
            'altura': 700,
            'pasta_scripts': 'scripts',
            'pasta_relatorios': 'relatorios_gerados',
            'max_arquivos': 10,
            'tema': 'claro',
            'min_tentativas_urls': 30
        }
        
        self.carregar_configuracoes()
        
        self.root.title('Analisador de Relatórios BitDefender')
        
        # Define ícone da aplicação
        self.definir_icone()
        
        # Detecta tamanho da tela e ajusta automaticamente
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        
        # Calcula tamanho ideal (70% da tela)
        width = min(self.config['largura'], int(screen_width * 0.7))
        height = min(self.config['altura'], int(screen_height * 0.7))
        
        # Centraliza
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self.root.minsize(800, 600)

        self.filepath = ""
        self.filepath2 = ""
        self.scripts_disponiveis = {}
        self.analysis_type = tk.StringVar(value=None)

        self.carregar_scripts_analise()

        # Frame principal com grid configurável
        main_frame = tk.Frame(root, padx=10, pady=10)
        main_frame.pack(fill="both", expand=True)
        
        # Configura grid para redimensionamento
        main_frame.grid_rowconfigure(3, weight=1)  # Área de resultados expande
        main_frame.grid_columnconfigure(0, weight=1)

        # Cabeçalho
        header_frame = tk.Frame(main_frame)
        header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        header_frame.grid_columnconfigure(0, weight=1)
        
        title_label = tk.Label(header_frame, text="🛡️ BitDefender Report Analyzer", font=('Arial', 14, 'bold'))
        title_label.grid(row=0, column=0, sticky="w")
        
        config_btn = tk.Button(header_frame, text="⚙️", command=self.abrir_configuracoes, font=('Arial', 10), width=3)
        config_btn.grid(row=0, column=1, padx=5)
        


        # Container superior (análise + arquivos)
        top_container = tk.Frame(main_frame)
        top_container.grid(row=1, column=0, sticky="ew", pady=5)
        top_container.grid_columnconfigure(0, weight=1)
        
        # 1. Seleção do tipo de análise com abas por pastas
        options_frame = tk.LabelFrame(top_container, text="1. Tipo de Análise", padx=10, pady=10)
        options_frame.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        options_frame.grid_columnconfigure(0, weight=1)
        options_frame.grid_rowconfigure(0, weight=1)
        
        if not self.scripts_rotina and not self.scripts_gerais:
            tk.Label(options_frame, text="Nenhum script encontrado", fg="red").grid(row=0, column=0, sticky="w", pady=5)
        else:
            # Cria notebook para abas
            notebook = ttk.Notebook(options_frame)
            notebook.grid(row=0, column=0, sticky="nsew")
            
            primeiro_script = True
            
            # Aba Análises de Rotina (pasta scripts/rotina)
            if self.scripts_rotina:
                frame_rotina = ttk.Frame(notebook)
                notebook.add(frame_rotina, text="🔄 Rotina")
                frame_rotina.grid_columnconfigure(0, weight=1)
                frame_rotina.grid_columnconfigure(1, weight=1)
                
                scripts_rotina = list(self.scripts_rotina.keys())
                meio = (len(scripts_rotina) + 1) // 2
                
                # Ordena por numeração do arquivo
                scripts_rotina_ordenados = self.ordenar_por_numeracao(scripts_rotina, 'rotina')
                meio = (len(scripts_rotina_ordenados) + 1) // 2
                
                # Coluna 1
                for i, nome in enumerate(scripts_rotina_ordenados[:meio]):
                    rb = tk.Radiobutton(frame_rotina, text=nome, variable=self.analysis_type, 
                                       value=nome, command=self.on_analysis_change, anchor="w",
                                       font=('Arial', 9), padx=5, pady=2)
                    rb.grid(row=i, column=0, sticky="w")
                    if primeiro_script:
                        rb.select()
                        primeiro_script = False
                
                # Coluna 2
                for i, nome in enumerate(scripts_rotina_ordenados[meio:]):
                    rb = tk.Radiobutton(frame_rotina, text=nome, variable=self.analysis_type, 
                                       value=nome, command=self.on_analysis_change, anchor="w",
                                       font=('Arial', 9), padx=5, pady=2)
                    rb.grid(row=i, column=1, sticky="w")
            
            # Aba Análises Gerais (pasta scripts/gerais)
            if self.scripts_gerais:
                frame_gerais = ttk.Frame(notebook)
                notebook.add(frame_gerais, text="📊 Gerais")
                frame_gerais.grid_columnconfigure(0, weight=1)
                frame_gerais.grid_columnconfigure(1, weight=1)
                
                scripts_gerais = list(self.scripts_gerais.keys())
                meio = (len(scripts_gerais) + 1) // 2
                
                # Ordena por numeração do arquivo
                scripts_gerais_ordenados = self.ordenar_por_numeracao(scripts_gerais, 'gerais')
                meio = (len(scripts_gerais_ordenados) + 1) // 2
                
                # Coluna 1
                for i, nome in enumerate(scripts_gerais_ordenados[:meio]):
                    rb = tk.Radiobutton(frame_gerais, text=nome, variable=self.analysis_type, 
                                       value=nome, command=self.on_analysis_change, anchor="w",
                                       font=('Arial', 9), padx=5, pady=2)
                    rb.grid(row=i, column=0, sticky="w")
                    if primeiro_script and not self.scripts_rotina:
                        rb.select()
                        primeiro_script = False
                
                # Coluna 2
                for i, nome in enumerate(scripts_gerais_ordenados[meio:]):
                    rb = tk.Radiobutton(frame_gerais, text=nome, variable=self.analysis_type, 
                                       value=nome, command=self.on_analysis_change, anchor="w",
                                       font=('Arial', 9), padx=5, pady=2)
                    rb.grid(row=i, column=1, sticky="w")

        # 2. Seleção de arquivos
        file_frame = tk.LabelFrame(top_container, text="2. Arquivos", padx=10, pady=5)
        file_frame.grid(row=1, column=0, sticky="ew", padx=5, pady=5)
        file_frame.grid_columnconfigure(0, weight=1)
        
        # Arquivo 1
        file1_frame = tk.Frame(file_frame)
        file1_frame.grid(row=0, column=0, sticky="ew", pady=2)
        file1_frame.grid_columnconfigure(0, weight=1)
        self.file_label = tk.Label(file1_frame, text="Nenhum arquivo selecionado", fg="gray", anchor="w")
        self.file_label.grid(row=0, column=0, sticky="ew", padx=5)
        tk.Button(file1_frame, text="Selecionar CSV", command=self.select_file, width=15).grid(row=0, column=1)
        
        # Arquivo 2
        self.file2_frame = tk.Frame(file_frame)
        self.file2_frame.grid_columnconfigure(0, weight=1)
        self.file2_label = tk.Label(self.file2_frame, text="Nenhum segundo arquivo", fg="gray", anchor="w")
        self.file2_label.grid(row=0, column=0, sticky="ew", padx=5)
        tk.Button(self.file2_frame, text="Selecionar CSV", command=self.select_file2, width=15).grid(row=0, column=1)

        # 3. Botão análise
        self.analyze_button = tk.Button(top_container, text="3. Analisar", command=self.run_analysis, 
                                       state="disabled", font=('Arial', 10, 'bold'), height=2)
        self.analyze_button.grid(row=2, column=0, sticky="ew", padx=5, pady=10)

        # 4. Área de resultados + arquivos (redimensionável com PanedWindow)
        paned = tk.PanedWindow(main_frame, orient=tk.HORIZONTAL, sashwidth=5, sashrelief=tk.RAISED)
        paned.grid(row=3, column=0, sticky="nsew", pady=5)
        
        # Resultados
        results_frame = tk.LabelFrame(paned, text="Resultados", padx=5, pady=5)
        results_frame.grid_rowconfigure(0, weight=1)
        results_frame.grid_columnconfigure(0, weight=1)
        
        self.results_text = scrolledtext.ScrolledText(results_frame, wrap=tk.WORD, state="disabled")
        self.results_text.grid(row=0, column=0, sticky="nsew")
        
        paned.add(results_frame, minsize=300)
        
        # Arquivos gerados
        files_frame = tk.LabelFrame(paned, text="Arquivos Gerados", padx=5, pady=5)
        files_frame.grid_rowconfigure(1, weight=1)
        files_frame.grid_columnconfigure(0, weight=1)
        
        # Botões
        btn_frame = tk.Frame(files_frame)
        btn_frame.grid(row=0, column=0, sticky="ew", pady=(0, 5))
        btn_frame.grid_columnconfigure(0, weight=1)
        btn_frame.grid_columnconfigure(1, weight=1)
        tk.Button(btn_frame, text="Abrir Pasta", command=self.abrir_pasta_relatorios).grid(row=0, column=0, sticky="ew", padx=(0, 2))
        tk.Button(btn_frame, text="Limpar", command=self.limpar_relatorios).grid(row=0, column=1, sticky="ew", padx=(2, 0))
        
        # Lista
        self.files_listbox = tk.Listbox(files_frame, font=('Arial', 8))
        self.files_listbox.grid(row=1, column=0, sticky="nsew")
        self.files_listbox.bind("<Double-Button-1>", self.abrir_arquivo_selecionado)
        
        tk.Label(files_frame, text="Duplo clique para abrir", font=('Arial', 7), fg="gray").grid(row=2, column=0, pady=(5, 0))
        
        paned.add(files_frame, minsize=200)

        # Marca d'água discreta
        watermark = tk.Label(root, text="SUEHTAM", font=('Arial', 8), fg="#888888", relief="solid", bd=1)
        watermark.place(relx=0.5, rely=1.0, anchor="s", y=-5)

        # Inicializa
        self.on_analysis_change()
        self.atualizar_arquivos()

    def carregar_configuracoes(self):
        """Carrega configurações do arquivo config.txt."""
        try:
            if os.path.exists('config.txt'):
                with open('config.txt', 'r', encoding='utf-8') as f:
                    for linha in f:
                        if '=' in linha and not linha.strip().startswith('#'):
                            chave, valor = linha.strip().split('=', 1)
                            if chave in self.config:
                                if chave in ['largura', 'altura', 'max_arquivos']:
                                    self.config[chave] = int(valor)
                                elif chave in ['max_arquivos', 'min_tentativas_urls']:
                                    self.config[chave] = int(valor)

                                else:
                                    self.config[chave] = valor
        except (IOError, OSError) as e:
            registrar_erro("E008", detalhe="Falha ao ler config.txt", exc=e)
        except Exception as e:
            registrar_erro("E010", detalhe="Erro inesperado ao carregar configurações", exc=e)
    
    def salvar_configuracoes(self):
        """Salva configurações no arquivo config.txt."""
        try:
            with open('config.txt', 'w', encoding='utf-8') as f:
                f.write("# Configurações do BitDefender Report Analyzer\n")
                f.write("# Modifique os valores conforme necessário\n\n")
                for chave, valor in self.config.items():
                    f.write(f"{chave}={valor}\n")
        except (IOError, OSError) as e:
            registrar_erro("E006", detalhe="Falha ao salvar config.txt", exc=e)
            messagebox.showerror("Erro", f"Erro ao salvar configurações: {e}")
        except Exception as e:
            registrar_erro("E010", detalhe="Erro inesperado ao salvar configurações", exc=e)
            messagebox.showerror("Erro", f"Erro inesperado ao salvar configurações: {e}")
    
    def carregar_scripts_analise(self):
        self.scripts_rotina = {}
        self.scripts_gerais = {}
        self.scripts_disponiveis = {}  # Mantém para compatibilidade
        
        pasta_scripts = self.config['pasta_scripts']
        
        # Carrega scripts da pasta rotina
        pasta_rotina = os.path.join(pasta_scripts, 'rotina')
        if os.path.isdir(pasta_rotina):
            for nome_arquivo in sorted(glob.glob(os.path.join(pasta_rotina, "*.py"))):
                try:
                    spec = importlib.util.spec_from_file_location(nome_arquivo, nome_arquivo)
                    plugin_module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(plugin_module)

                    if hasattr(plugin_module, 'NOME_ANALISE') and hasattr(plugin_module, 'analisar'):
                        nome = plugin_module.NOME_ANALISE
                        funcao = plugin_module.analisar
                        self.scripts_rotina[nome] = funcao
                        self.scripts_disponiveis[nome] = funcao
                except Exception as e:
                    registrar_erro("E007", detalhe=f"Script de rotina: {nome_arquivo}", exc=e)
        
        # Carrega scripts da pasta gerais
        pasta_gerais = os.path.join(pasta_scripts, 'gerais')
        if os.path.isdir(pasta_gerais):
            for nome_arquivo in sorted(glob.glob(os.path.join(pasta_gerais, "*.py"))):
                try:
                    spec = importlib.util.spec_from_file_location(nome_arquivo, nome_arquivo)
                    plugin_module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(plugin_module)

                    if hasattr(plugin_module, 'NOME_ANALISE') and hasattr(plugin_module, 'analisar'):
                        nome = plugin_module.NOME_ANALISE
                        funcao = plugin_module.analisar
                        self.scripts_gerais[nome] = funcao
                        self.scripts_disponiveis[nome] = funcao
                except Exception as e:
                    registrar_erro("E007", detalhe=f"Script geral: {nome_arquivo}", exc=e)
        
        # Fallback: carrega da pasta principal se as subpastas não existirem
        if not self.scripts_rotina and not self.scripts_gerais and os.path.isdir(pasta_scripts):
            for nome_arquivo in sorted(glob.glob(os.path.join(pasta_scripts, "*.py"))):
                try:
                    spec = importlib.util.spec_from_file_location(nome_arquivo, nome_arquivo)
                    plugin_module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(plugin_module)

                    if hasattr(plugin_module, 'NOME_ANALISE') and hasattr(plugin_module, 'analisar'):
                        nome = plugin_module.NOME_ANALISE
                        funcao = plugin_module.analisar
                        # Classifica automaticamente por nome
                        if any(palavra in nome.lower() for palavra in ['módulo', 'modulo', 'dual boot', 'mac duplicado', 'endpoint', 'scan']):
                            self.scripts_rotina[nome] = funcao
                        else:
                            self.scripts_gerais[nome] = funcao
                        self.scripts_disponiveis[nome] = funcao
                except Exception as e:
                    registrar_erro("E007", detalhe=f"Script (fallback): {nome_arquivo}", exc=e)
    
    def ordenar_por_numeracao(self, scripts_nomes, pasta):
        """Ordena scripts pela numeração do arquivo."""
        # Cria lista com (numero, nome_analise)
        scripts_com_numero = []
        
        for nome_analise in scripts_nomes:
            # Procura o arquivo correspondente
            pasta_completa = os.path.join(self.config['pasta_scripts'], pasta)
            for arquivo in glob.glob(os.path.join(pasta_completa, "*.py")):
                try:
                    spec = importlib.util.spec_from_file_location(arquivo, arquivo)
                    plugin_module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(plugin_module)
                    
                    if hasattr(plugin_module, 'NOME_ANALISE') and plugin_module.NOME_ANALISE == nome_analise:
                        # Extrai número do nome do arquivo
                        nome_arquivo = os.path.basename(arquivo)
                        try:
                            numero = int(nome_arquivo.split('_')[0])
                        except:
                            numero = 999  # Scripts sem número vão para o final
                        
                        scripts_com_numero.append((numero, nome_analise))
                        break
                except:
                    continue
        
        # Ordena por número e retorna apenas os nomes
        scripts_com_numero.sort(key=lambda x: x[0])
        return [nome for numero, nome in scripts_com_numero]

    def on_analysis_change(self):
        nome_analise = self.analysis_type.get()
        scripts_2_arquivos = ["Endpoints sem KACE", "Máquinas sem BitDefender", "Máquinas sem BitDefender (Lógica Simples)", "🔍 Debug Matching (Falsos Positivos)"]
        
        if nome_analise and ("Comparação" in nome_analise or nome_analise in scripts_2_arquivos):
            self.file2_frame.grid(row=1, column=0, sticky="ew", pady=2)
        else:
            self.file2_frame.grid_forget()
            self.filepath2 = ""
            self.file2_label.config(text="Nenhum segundo arquivo", fg="gray")
        self.update_analyze_button()
    
    def select_file(self):
        filepath = filedialog.askopenfilename(title="Selecione o relatório", filetypes=(("CSV", "*.csv"), ("Todos", "*.*")))
        if filepath:
            self.filepath = filepath
            nome = os.path.basename(filepath)
            self.file_label.config(text=nome if len(nome) < 50 else nome[:47] + "...", fg="black")
            self.update_analyze_button()
    
    def select_file2(self):
        filepath = filedialog.askopenfilename(title="Selecione o segundo relatório", filetypes=(("CSV", "*.csv"), ("Todos", "*.*")))
        if filepath:
            self.filepath2 = filepath
            nome = os.path.basename(filepath)
            self.file2_label.config(text=nome if len(nome) < 50 else nome[:47] + "...", fg="black")
            self.update_analyze_button()
    
    def update_analyze_button(self):
        nome_analise = self.analysis_type.get()
        # Scripts que precisam de 2 arquivos
        scripts_2_arquivos = ["Endpoints sem KACE", "Máquinas sem BitDefender", "Máquinas sem BitDefender (Lógica Simples)", "🔍 Debug Matching (Falsos Positivos)"]
        
        if nome_analise and ("Comparação" in nome_analise or nome_analise in scripts_2_arquivos):
            if self.filepath and self.filepath2:
                self.analyze_button.config(state="normal")
            else:
                self.analyze_button.config(state="disabled")
        else:
            if self.filepath:
                self.analyze_button.config(state="normal")
            else:
                self.analyze_button.config(state="disabled")

    def run_analysis(self):
        if not self.filepath:
            messagebox.showwarning("Aviso", "Por favor, selecione um arquivo CSV primeiro.")
            return

        try:
            df = None
            df2 = None
            encodings = ['utf-8-sig', 'utf-8', 'latin1', 'cp1252']
            
            # Lê o primeiro arquivo
            for encoding in encodings:
                try:
                    df = pd.read_csv(self.filepath, encoding=encoding, on_bad_lines='skip', sep=',', quotechar='"')
                    break
                except:
                    continue
            
            if df is None:
                raise Exception("Não foi possível ler o primeiro arquivo")
            
            df.dropna(axis=1, how='all', inplace=True)
            df._csv_path = self.filepath  # Armazena caminho do arquivo original
            
            # Lê o segundo arquivo se necessário
            nome_analise = self.analysis_type.get()
            scripts_2_arquivos = ["Endpoints sem KACE", "Máquinas sem BitDefender", "Máquinas sem BitDefender (Lógica Simples)"]
            
            if nome_analise and ("Comparação" in nome_analise or nome_analise in scripts_2_arquivos) and self.filepath2:
                for encoding in encodings:
                    try:
                        df2 = pd.read_csv(self.filepath2, encoding=encoding, on_bad_lines='skip', sep=',', quotechar='"')
                        break
                    except:
                        continue
                
                if df2 is None:
                    raise Exception("Não foi possível ler o segundo arquivo")
                
                df2.dropna(axis=1, how='all', inplace=True)
                df2._csv_path = self.filepath2  # Armazena caminho do arquivo original
            
        except FileNotFoundError as e:
            registrar_erro("E002", detalhe=self.filepath, exc=e)
            messagebox.showerror("Erro de Leitura", "Arquivo não encontrado")
            return
        except pd.errors.EmptyDataError as e:
            registrar_erro("E003", detalhe=self.filepath, exc=e)
            messagebox.showerror("Erro de Leitura", "Arquivo CSV vazio ou inválido")
            return
        except UnicodeDecodeError as e:
            registrar_erro("E004", detalhe=self.filepath, exc=e)
            messagebox.showerror("Erro de Leitura", "Problema de codificação do arquivo")
            return
        except Exception as e:
            registrar_erro("E010", detalhe=f"Falha ao ler arquivo: {self.filepath}", exc=e)
            messagebox.showerror("Erro de Leitura", f"Erro inesperado: {e}")
            return

        self.results_text.config(state="normal")
        self.results_text.delete(1.0, tk.END)

        nome_analise_selecionada = self.analysis_type.get()
        funcao_analise = self.scripts_disponiveis.get(nome_analise_selecionada)

        if funcao_analise:
            # Scripts que precisam de 2 arquivos
            scripts_2_arquivos = ["Endpoints sem KACE", "Máquinas sem BitDefender", "Máquinas sem BitDefender (Lógica Simples)", "🔍 Debug Matching (Falsos Positivos)"]
            
            # Adiciona configurações aos DataFrames
            df.min_tentativas_urls = self.get_min_tentativas_urls()
            if df2 is not None:
                df2.min_tentativas_urls = self.get_min_tentativas_urls()
            
            if nome_analise_selecionada and ("Comparação" in nome_analise_selecionada or nome_analise_selecionada in scripts_2_arquivos) and df2 is not None:
                resultado = funcao_analise(df, df2)
            else:
                resultado = funcao_analise(df)
            self.results_text.insert(tk.END, resultado)
        else:
            self.results_text.insert(tk.END, "Erro: Análise selecionada não encontrada.")
        
        self.results_text.config(state="disabled")
        self.atualizar_arquivos()

    def limpar_relatorios(self):
        """Remove todos os arquivos da pasta relatorios_gerados."""
        if not os.path.exists("relatorios_gerados"):
            messagebox.showinfo("Informação", "Pasta de relatórios não encontrada.")
            return
        
        arquivos = []
        for root, dirs, files in os.walk("relatorios_gerados"):
            for file in files:
                arquivos.append(os.path.join(root, file))
        
        if not arquivos:
            messagebox.showinfo("Informação", "Nenhum relatório encontrado para limpar.")
            return
        
        resposta = messagebox.askyesno(
            "Confirmar Limpeza",
            f"Deseja excluir {len(arquivos)} arquivo(s) gerado(s)?\n\nEsta ação não pode ser desfeita."
        )
        
        if resposta:
            try:
                arquivos_removidos = 0
                for arquivo in arquivos:
                    try:
                        os.remove(arquivo)
                        arquivos_removidos += 1
                    except:
                        pass
                
                messagebox.showinfo("Sucesso", f"{arquivos_removidos} arquivo(s) removido(s) com sucesso.")
                self.atualizar_arquivos()
            except (OSError, PermissionError) as e:
                messagebox.showerror("Erro", f"Erro ao limpar relatórios: {e}")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro inesperado ao limpar relatórios: {e}")

    def atualizar_arquivos(self):
        """Atualiza a lista de arquivos gerados."""
        self.files_listbox.delete(0, tk.END)
        
        if not os.path.exists("relatorios_gerados"):
            return
        
        arquivos = []
        for root, dirs, files in os.walk("relatorios_gerados"):
            for file in files:
                caminho = os.path.join(root, file)
                arquivos.append((caminho, os.path.getmtime(caminho)))
        
        arquivos.sort(key=lambda x: x[1], reverse=True)
        max_arquivos = self.config.get('max_arquivos', 10)
        for caminho, _ in arquivos[:max_arquivos]:
            nome = os.path.basename(caminho)
            self.files_listbox.insert(tk.END, nome)

    def abrir_pasta_relatorios(self):
        """Abre a pasta de relatórios gerados."""
        pasta = "relatorios_gerados"
        if not os.path.exists(pasta):
            os.makedirs(pasta)
        
        try:
            pasta_abs = os.path.abspath(pasta)
            if not os.path.exists(pasta_abs):
                messagebox.showerror("Erro", "Pasta não encontrada")
                return
            
            if platform.system() == "Windows":
                os.startfile(pasta_abs)
            elif platform.system() == "Darwin":
                subprocess.run(["open", pasta_abs], check=False)
            else:
                subprocess.run(["xdg-open", pasta_abs], check=False)
        except (OSError, subprocess.SubprocessError) as e:
            messagebox.showerror("Erro", f"Não foi possível abrir a pasta: {e}")

    def abrir_arquivo_selecionado(self, event):
        """Abre o arquivo selecionado na lista."""
        selection = self.files_listbox.curselection()
        if not selection:
            return
        
        nome_arquivo = self.files_listbox.get(selection[0])
        
        for root, dirs, files in os.walk("relatorios_gerados"):
            if nome_arquivo in files:
                caminho_completo = os.path.join(root, nome_arquivo)
                try:
                    caminho_abs = os.path.abspath(caminho_completo)
                    if not os.path.exists(caminho_abs):
                        messagebox.showerror("Erro", "Arquivo não encontrado")
                        return
                    
                    if platform.system() == "Windows":
                        os.startfile(caminho_abs)
                    elif platform.system() == "Darwin":
                        subprocess.run(["open", caminho_abs], check=False)
                    else:
                        subprocess.run(["xdg-open", caminho_abs], check=False)
                except (OSError, subprocess.SubprocessError) as e:
                    messagebox.showerror("Erro", f"Não foi possível abrir o arquivo: {e}")
                break
    
    def abrir_configuracoes(self):
        """Abre janela de configurações otimizada."""
        config_window = tk.Toplevel(self.root)
        config_window.title("⚙️ Configurações")
        config_window.transient(self.root)
        config_window.grab_set()
        
        # Tamanho adaptável
        screen_w = config_window.winfo_screenwidth()
        screen_h = config_window.winfo_screenheight()
        w, h = min(700, int(screen_w * 0.6)), min(650, int(screen_h * 0.7))
        x, y = (screen_w - w) // 2, (screen_h - h) // 2
        config_window.geometry(f"{w}x{h}+{x}+{y}")
        config_window.minsize(600, 500)
        
        # Frame principal com grid
        main_frame = tk.Frame(config_window, padx=15, pady=15)
        main_frame.pack(fill="both", expand=True)
        main_frame.grid_rowconfigure(1, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Título
        tk.Label(main_frame, text="⚙️ Configurações", font=('Arial', 14, 'bold')).grid(row=0, column=0, pady=(0, 15))
        
        # Notebook para abas
        notebook = ttk.Notebook(main_frame)
        notebook.grid(row=1, column=0, sticky="nsew")
        
        # Aba Configurações
        tab_config = tk.Frame(notebook)
        notebook.add(tab_config, text="Configurações")
        
        # PanedWindow para áreas redimensionáveis
        paned = tk.PanedWindow(tab_config, orient=tk.HORIZONTAL, sashwidth=3)
        paned.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Painel esquerdo - Configurações
        left_frame = tk.LabelFrame(paned, text="Configurações", padx=10, pady=10)
        left_frame.grid_columnconfigure(1, weight=1)
        
        configs = [
            ("Largura:", "largura", 10),
            ("Altura:", "altura", 10),
            ("Pasta Scripts:", "pasta_scripts", 25),
            ("Pasta Relatórios:", "pasta_relatorios", 25),
            ("Máx. Arquivos:", "max_arquivos", 10)
        ]
        
        self.config_entries = {}
        for i, (label, key, width) in enumerate(configs):
            tk.Label(left_frame, text=label, font=('Arial', 9)).grid(row=i, column=0, sticky="w", pady=3)
            entry = tk.Entry(left_frame, width=width, font=('Arial', 9))
            entry.grid(row=i, column=1, sticky="ew", padx=(10, 0), pady=3)
            entry.insert(0, str(self.config[key]))
            self.config_entries[key] = entry
        
        # Scale para filtro de URLs
        tk.Label(left_frame, text="Min. URLs:", font=('Arial', 9)).grid(row=len(configs), column=0, sticky="w", pady=3)
        self.min_urls_var = tk.IntVar(value=self.config['min_tentativas_urls'])
        scale_frame = tk.Frame(left_frame)
        scale_frame.grid(row=len(configs), column=1, sticky="ew", padx=(10, 0), pady=3)
        tk.Scale(scale_frame, from_=10, to=100, orient="horizontal", variable=self.min_urls_var, length=150, font=('Arial', 8)).pack(side="left")
        tk.Label(scale_frame, textvariable=self.min_urls_var, font=('Arial', 8), width=3).pack(side="left", padx=(5, 0))
        

        
        paned.add(left_frame, minsize=300)
        
        # Painel direito - Scripts e Info
        right_frame = tk.Frame(paned)
        right_frame.grid_rowconfigure(1, weight=1)
        right_frame.grid_columnconfigure(0, weight=1)
        
        # Info
        info_frame = tk.LabelFrame(right_frame, text="Sistema", padx=10, pady=10)
        info_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        info_text = f"Scripts: {len(self.scripts_disponiveis)}\nVersão: 1.0 Oficial\nCriador: Matheus Guerzoni\nEncodings: utf-8-sig, utf-8, latin1, cp1252"
        tk.Label(info_frame, text=info_text, justify="left", font=('Arial', 9)).pack(anchor="w")
        
        # Scripts
        scripts_frame = tk.LabelFrame(right_frame, text="Scripts Disponíveis", padx=10, pady=10)
        scripts_frame.grid(row=1, column=0, sticky="nsew")
        scripts_frame.grid_rowconfigure(0, weight=1)
        scripts_frame.grid_columnconfigure(0, weight=1)
        
        scripts_listbox = tk.Listbox(scripts_frame, font=('Arial', 8))
        scripts_listbox.grid(row=0, column=0, sticky="nsew")
        
        scrollbar = tk.Scrollbar(scripts_frame, orient="vertical", command=scripts_listbox.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        scripts_listbox.configure(yscrollcommand=scrollbar.set)
        
        for i, nome in enumerate(sorted(self.scripts_disponiveis.keys()), 1):
            scripts_listbox.insert(tk.END, f"{i:02d}. {nome}")
        
        paned.add(right_frame, minsize=250)
        
        # Aba Filtros
        tab_filtros = tk.Frame(notebook)
        notebook.add(tab_filtros, text="Filtros")
        
        filtros_main = tk.Frame(tab_filtros, padx=15, pady=15)
        filtros_main.pack(fill="both", expand=True)
        filtros_main.grid_rowconfigure(1, weight=1)
        filtros_main.grid_columnconfigure(0, weight=1)
        
        tk.Label(filtros_main, text="🔧 Configuração de Filtros", font=('Arial', 12, 'bold')).grid(row=0, column=0, pady=(0, 15))
        
        # Botões para configurar filtros
        btn_filtros_frame = tk.Frame(filtros_main)
        btn_filtros_frame.grid(row=1, column=0, sticky="ew", pady=(0, 15))
        
        tk.Button(btn_filtros_frame, text="🔍 Filtros Gerais", command=self.configurar_filtros_gerais,
                 font=('Arial', 10), padx=15, pady=8).pack(side="left", padx=(0, 10))
        
        tk.Button(btn_filtros_frame, text="🚫 Endpoints Excluir", command=self.configurar_endpoints_excluir,
                 font=('Arial', 10), padx=15, pady=8).pack(side="left", padx=(10, 0))
        
        # Área de informações dos filtros
        info_filtros_frame = tk.LabelFrame(filtros_main, text="Status dos Filtros", padx=10, pady=10)
        info_filtros_frame.grid(row=2, column=0, sticky="nsew", pady=(15, 0))
        info_filtros_frame.grid_rowconfigure(0, weight=1)
        info_filtros_frame.grid_columnconfigure(0, weight=1)
        
        self.filtros_info_text = scrolledtext.ScrolledText(info_filtros_frame, height=15, font=('Arial', 9))
        self.filtros_info_text.grid(row=0, column=0, sticky="nsew")
        
        self.atualizar_info_filtros()
        

        
        # Botões
        btn_frame = tk.Frame(main_frame)
        btn_frame.grid(row=2, column=0, sticky="ew", pady=(15, 0))
        
        tk.Button(btn_frame, text="💾 Salvar", command=lambda: self.salvar_config_gui(config_window), font=('Arial', 9)).pack(side="left")
        tk.Button(btn_frame, text="📂 Scripts", command=self.abrir_pasta_scripts, font=('Arial', 9)).pack(side="left", padx=(10, 0))
        tk.Button(btn_frame, text="❌ Fechar", command=config_window.destroy, font=('Arial', 9)).pack(side="right")
    
    def salvar_config_gui(self, window):
        """Salva configurações da GUI."""
        try:
            for key, entry in self.config_entries.items():
                value = entry.get()
                if key in ['largura', 'altura', 'max_arquivos', 'min_tentativas_urls']:
                    self.config[key] = int(value)
                else:
                    self.config[key] = value
            
            self.config['min_tentativas_urls'] = self.min_urls_var.get()
            

            
            self.salvar_configuracoes()
            self.atualizar_arquivos()
            
            messagebox.showinfo("Sucesso", "Configurações salvas!")
            window.destroy()
            
        except ValueError:
            messagebox.showerror("Erro", "Valores numéricos inválidos!")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro: {e}")
    
    def abrir_pasta_scripts(self):
        """Abre a pasta de scripts."""
        pasta = self.config['pasta_scripts']
        if not os.path.exists(pasta):
            messagebox.showwarning("Aviso", "Pasta não encontrada.")
            return
        
        try:
            if platform.system() == "Windows":
                os.startfile(os.path.abspath(pasta))
            elif platform.system() == "Darwin":
                subprocess.run(["open", pasta], check=False)
            else:
                subprocess.run(["xdg-open", pasta], check=False)
        except Exception as e:
            messagebox.showerror("Erro", f"Erro: {e}")
    

    

    
    def configurar_filtros_gerais(self):
        """Abre interface para configurar filtros gerais (KACE e BitDefender)."""
        self.abrir_interface_filtros("Gerais", "filtros_kace.json", "Nome do sistema / Nome do Endpoint")
    
    def configurar_endpoints_excluir(self):
        """Abre interface para configurar endpoints a serem excluídos."""
        self.abrir_interface_endpoints_excluir()
    

    
    def abrir_interface_filtros(self, tipo, arquivo_json, coluna_referencia):
        """Interface moderna para configurar filtros."""
        import json
        
        # Carrega filtros existentes
        try:
            if os.path.exists(f'config/{arquivo_json}'):
                with open(f'config/{arquivo_json}', 'r', encoding='utf-8') as f:
                    filtros_atuais = json.load(f)
            else:
                filtros_atuais = ['BWX'] if tipo == 'KACE' else []
        except:
            filtros_atuais = ['BWX'] if tipo == 'KACE' else []
        
        # Cria janela
        filtros_window = tk.Toplevel(self.root)
        filtros_window.title(f"🔧 Filtros {tipo}")
        filtros_window.geometry("600x700")
        filtros_window.transient(self.root)
        filtros_window.grab_set()
        
        # Centraliza
        filtros_window.update_idletasks()
        x = (filtros_window.winfo_screenwidth() // 2) - (300)
        y = (filtros_window.winfo_screenheight() // 2) - (350)
        filtros_window.geometry(f"600x700+{x}+{y}")
        
        main_frame = tk.Frame(filtros_window, padx=20, pady=20)
        main_frame.pack(fill="both", expand=True)
        main_frame.grid_rowconfigure(2, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Título
        tk.Label(main_frame, text=f"🔧 Configurar Filtros {tipo}", 
                font=('Arial', 14, 'bold')).grid(row=0, column=0, pady=(0, 15))
        
        # Explicação
        info_text = f"Configure textos que devem ser EXCLUÍDOS da coluna '{coluna_referencia}'.\nMáquinas que contenham estes textos serão removidas da análise."
        tk.Label(main_frame, text=info_text, font=('Arial', 10), 
                wraplength=550, justify="left", fg="#34495e").grid(row=1, column=0, pady=(0, 15))
        
        # Frame com lista de filtros
        list_frame = tk.LabelFrame(main_frame, text="Filtros Configurados", padx=10, pady=10)
        list_frame.grid(row=2, column=0, sticky="nsew", pady=(0, 15))
        list_frame.grid_rowconfigure(0, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)
        
        # Listbox com scrollbar
        listbox_frame = tk.Frame(list_frame)
        listbox_frame.grid(row=0, column=0, sticky="nsew")
        listbox_frame.grid_rowconfigure(0, weight=1)
        listbox_frame.grid_columnconfigure(0, weight=1)
        
        filtros_listbox = tk.Listbox(listbox_frame, font=('Arial', 10), selectmode=tk.EXTENDED)
        filtros_listbox.grid(row=0, column=0, sticky="nsew")
        
        scrollbar_list = tk.Scrollbar(listbox_frame, orient="vertical", command=filtros_listbox.yview)
        scrollbar_list.grid(row=0, column=1, sticky="ns")
        filtros_listbox.configure(yscrollcommand=scrollbar_list.set)
        
        # Popula listbox
        for filtro in sorted(filtros_atuais):
            filtros_listbox.insert(tk.END, filtro)
        
        # Botões para gerenciar lista
        btn_list_frame = tk.Frame(list_frame)
        btn_list_frame.grid(row=1, column=0, sticky="ew", pady=(10, 0))
        
        def remover_selecionados():
            selecionados = filtros_listbox.curselection()
            for i in reversed(selecionados):
                filtros_listbox.delete(i)
        
        tk.Button(btn_list_frame, text="❌ Remover Selecionados", command=remover_selecionados,
                 font=('Arial', 9), bg="#e74c3c", fg="white").pack(side="left")
        
        def limpar_todos():
            if messagebox.askyesno("Confirmar", "Deseja remover todos os filtros?"):
                filtros_listbox.delete(0, tk.END)
        
        tk.Button(btn_list_frame, text="🗑️ Limpar Todos", command=limpar_todos,
                 font=('Arial', 9), bg="#95a5a6", fg="white").pack(side="right")
        
        # Frame para adicionar novo filtro
        add_frame = tk.LabelFrame(main_frame, text="Adicionar Novo Filtro", padx=10, pady=10)
        add_frame.grid(row=3, column=0, sticky="ew", pady=(0, 15))
        add_frame.grid_columnconfigure(0, weight=1)
        
        # Campo de entrada
        entry_frame = tk.Frame(add_frame)
        entry_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        entry_frame.grid_columnconfigure(0, weight=1)
        
        tk.Label(entry_frame, text="Texto do Filtro:", font=('Arial', 10)).grid(row=0, column=0, sticky="w")
        
        filtro_entry = tk.Entry(entry_frame, font=('Arial', 10))
        filtro_entry.grid(row=1, column=0, sticky="ew", pady=(5, 0))
        
        def adicionar_filtro():
            filtro = filtro_entry.get().strip()
            if filtro:
                # Verifica se já existe
                items = [filtros_listbox.get(i) for i in range(filtros_listbox.size())]
                if filtro not in items:
                    filtros_listbox.insert(tk.END, filtro)
                    filtro_entry.delete(0, tk.END)
                    # Ordena a lista
                    items = [filtros_listbox.get(i) for i in range(filtros_listbox.size())]
                    filtros_listbox.delete(0, tk.END)
                    for item in sorted(items):
                        filtros_listbox.insert(tk.END, item)
                else:
                    messagebox.showwarning("Aviso", "Filtro já existe na lista!")
        
        btn_add_frame = tk.Frame(add_frame)
        btn_add_frame.grid(row=1, column=0, sticky="ew")
        
        tk.Button(btn_add_frame, text="➕ Adicionar", command=adicionar_filtro,
                 font=('Arial', 10), bg="#27ae60", fg="white", padx=20).pack(side="left")
        
        # Exemplos
        exemplos = {
            'Gerais': "Exemplos: BWX, SRV, TESTE, VM-, SERVIDOR, BACKUP"
        }
        exemplo_text = exemplos.get(tipo, "Exemplos: BWX, SRV, TESTE, VM-")
        tk.Label(add_frame, text=exemplo_text, font=('Arial', 8), fg="#7f8c8d").grid(row=2, column=0, sticky="w", pady=(5, 0))
        
        # Botões principais
        btn_frame = tk.Frame(main_frame)
        btn_frame.grid(row=4, column=0, sticky="ew")
        
        def salvar_filtros():
            filtros_lista = [filtros_listbox.get(i) for i in range(filtros_listbox.size())]
            try:
                os.makedirs('config', exist_ok=True)
                with open(f'config/{arquivo_json}', 'w', encoding='utf-8') as f:
                    json.dump(sorted(filtros_lista), f, ensure_ascii=False, indent=2)
                messagebox.showinfo("Sucesso", f"Filtros {tipo} salvos com {len(filtros_lista)} item(s)!")
                self.atualizar_info_filtros()
                filtros_window.destroy()
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao salvar filtros: {e}")
        
        tk.Button(btn_frame, text="✅ Salvar Filtros", command=salvar_filtros,
                 font=('Arial', 11), bg="#2ecc71", fg="white", padx=25, pady=10).pack(side="left")
        
        tk.Button(btn_frame, text="❌ Cancelar", command=filtros_window.destroy,
                 font=('Arial', 11), bg="#e74c3c", fg="white", padx=25, pady=10).pack(side="right")
        
        # Bind Enter para adicionar
        filtro_entry.bind('<Return>', lambda e: adicionar_filtro())
        
        # Foco no campo de entrada
        filtro_entry.focus_set()
    
    def definir_icone(self):
        """Define o ícone da aplicação."""
        try:
            # Tenta carregar ícone personalizado
            if os.path.exists('icon.ico'):
                self.root.iconbitmap('icon.ico')
                # Força atualização da barra de tarefas
                self.root.wm_iconbitmap('icon.ico')
            elif os.path.exists('assets/icon.ico'):
                self.root.iconbitmap('assets/icon.ico')
                self.root.wm_iconbitmap('assets/icon.ico')
            elif os.path.exists('config/icon.ico'):
                self.root.iconbitmap('config/icon.ico')
                self.root.wm_iconbitmap('config/icon.ico')
            else:
                # Cria ícone simples usando texto
                self.root.iconname('🛡️ Analisador')
            
            # Força atualização da janela
            self.root.update_idletasks()
            
        except Exception as e:
            # Se falhar, usa ícone padrão do sistema
            print(f"Não foi possível definir ícone: {e}")
            pass
    
    def abrir_interface_endpoints_excluir(self):
        """Interface para configurar endpoints a serem excluídos."""
        import json
        
        # Carrega endpoints existentes
        try:
            if os.path.exists('config/endpoints_excluir.json'):
                with open('config/endpoints_excluir.json', 'r', encoding='utf-8') as f:
                    endpoints_atuais = json.load(f)
            else:
                endpoints_atuais = []
        except:
            endpoints_atuais = []
        
        # Cria janela
        endpoints_window = tk.Toplevel(self.root)
        endpoints_window.title("🚫 Endpoints para Excluir")
        endpoints_window.geometry("600x700")
        endpoints_window.transient(self.root)
        endpoints_window.grab_set()
        
        # Centraliza
        endpoints_window.update_idletasks()
        x = (endpoints_window.winfo_screenwidth() // 2) - (300)
        y = (endpoints_window.winfo_screenheight() // 2) - (350)
        endpoints_window.geometry(f"600x700+{x}+{y}")
        
        main_frame = tk.Frame(endpoints_window, padx=20, pady=20)
        main_frame.pack(fill="both", expand=True)
        main_frame.grid_rowconfigure(2, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Título
        tk.Label(main_frame, text="🚫 Configurar Endpoints para Excluir", 
                font=('Arial', 14, 'bold')).grid(row=0, column=0, pady=(0, 15))
        
        # Explicação
        info_text = "Configure endpoints que devem ser EXCLUÍDOS da análise 'Endpoints sem KACE'.\nIsso é útil para remover servidores especiais, máquinas de teste, etc."
        tk.Label(main_frame, text=info_text, font=('Arial', 10), 
                wraplength=550, justify="left", fg="#34495e").grid(row=1, column=0, pady=(0, 15))
        
        # Frame com lista de endpoints
        list_frame = tk.LabelFrame(main_frame, text="Endpoints Configurados", padx=10, pady=10)
        list_frame.grid(row=2, column=0, sticky="nsew", pady=(0, 15))
        list_frame.grid_rowconfigure(0, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)
        
        # Listbox com scrollbar
        listbox_frame = tk.Frame(list_frame)
        listbox_frame.grid(row=0, column=0, sticky="nsew")
        listbox_frame.grid_rowconfigure(0, weight=1)
        listbox_frame.grid_columnconfigure(0, weight=1)
        
        endpoints_listbox = tk.Listbox(listbox_frame, font=('Arial', 10), selectmode=tk.EXTENDED)
        endpoints_listbox.grid(row=0, column=0, sticky="nsew")
        
        scrollbar_list = tk.Scrollbar(listbox_frame, orient="vertical", command=endpoints_listbox.yview)
        scrollbar_list.grid(row=0, column=1, sticky="ns")
        endpoints_listbox.configure(yscrollcommand=scrollbar_list.set)
        
        # Popula listbox
        for endpoint in sorted(endpoints_atuais):
            endpoints_listbox.insert(tk.END, endpoint)
        
        # Botões para gerenciar lista
        btn_list_frame = tk.Frame(list_frame)
        btn_list_frame.grid(row=1, column=0, sticky="ew", pady=(10, 0))
        
        def remover_selecionados():
            selecionados = endpoints_listbox.curselection()
            for i in reversed(selecionados):
                endpoints_listbox.delete(i)
        
        tk.Button(btn_list_frame, text="❌ Remover Selecionados", command=remover_selecionados,
                 font=('Arial', 9), bg="#e74c3c", fg="white").pack(side="left")
        
        def limpar_todos():
            if messagebox.askyesno("Confirmar", "Deseja remover todos os endpoints?"):
                endpoints_listbox.delete(0, tk.END)
        
        tk.Button(btn_list_frame, text="🗑️ Limpar Todos", command=limpar_todos,
                 font=('Arial', 9), bg="#95a5a6", fg="white").pack(side="right")
        
        # Frame para adicionar novo endpoint
        add_frame = tk.LabelFrame(main_frame, text="Adicionar Novo Endpoint", padx=10, pady=10)
        add_frame.grid(row=3, column=0, sticky="ew", pady=(0, 15))
        add_frame.grid_columnconfigure(0, weight=1)
        
        # Campo de entrada
        entry_frame = tk.Frame(add_frame)
        entry_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        entry_frame.grid_columnconfigure(0, weight=1)
        
        tk.Label(entry_frame, text="Nome do Endpoint:", font=('Arial', 10)).grid(row=0, column=0, sticky="w")
        
        endpoint_entry = tk.Entry(entry_frame, font=('Arial', 10))
        endpoint_entry.grid(row=1, column=0, sticky="ew", pady=(5, 0))
        
        def adicionar_endpoint():
            endpoint = endpoint_entry.get().strip()
            if endpoint:
                # Verifica se já existe
                items = [endpoints_listbox.get(i) for i in range(endpoints_listbox.size())]
                if endpoint not in items:
                    endpoints_listbox.insert(tk.END, endpoint)
                    endpoint_entry.delete(0, tk.END)
                    # Ordena a lista
                    items = [endpoints_listbox.get(i) for i in range(endpoints_listbox.size())]
                    endpoints_listbox.delete(0, tk.END)
                    for item in sorted(items):
                        endpoints_listbox.insert(tk.END, item)
                else:
                    messagebox.showwarning("Aviso", "Endpoint já existe na lista!")
        
        btn_add_frame = tk.Frame(add_frame)
        btn_add_frame.grid(row=1, column=0, sticky="ew")
        
        tk.Button(btn_add_frame, text="➕ Adicionar", command=adicionar_endpoint,
                 font=('Arial', 10), bg="#27ae60", fg="white", padx=20).pack(side="left")
        
        # Exemplos
        exemplos_text = "Exemplos: SERVIDOR-BACKUP, MAQUINA-TESTE.LOCAL.INATEL.BR, VM-DEV"
        tk.Label(add_frame, text=exemplos_text, font=('Arial', 8), fg="#7f8c8d").grid(row=2, column=0, sticky="w", pady=(5, 0))
        
        # Botões principais
        btn_frame = tk.Frame(main_frame)
        btn_frame.grid(row=4, column=0, sticky="ew")
        
        def salvar_endpoints():
            endpoints_lista = [endpoints_listbox.get(i) for i in range(endpoints_listbox.size())]
            try:
                os.makedirs('config', exist_ok=True)
                with open('config/endpoints_excluir.json', 'w', encoding='utf-8') as f:
                    json.dump(sorted(endpoints_lista), f, ensure_ascii=False, indent=2)
                messagebox.showinfo("Sucesso", f"Lista de exclusão salva com {len(endpoints_lista)} endpoint(s)!")
                self.atualizar_info_filtros()
                endpoints_window.destroy()
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao salvar lista: {e}")
        
        tk.Button(btn_frame, text="✅ Salvar Lista", command=salvar_endpoints,
                 font=('Arial', 11), bg="#2ecc71", fg="white", padx=25, pady=10).pack(side="left")
        
        tk.Button(btn_frame, text="❌ Cancelar", command=endpoints_window.destroy,
                 font=('Arial', 11), bg="#e74c3c", fg="white", padx=25, pady=10).pack(side="right")
        
        # Bind Enter para adicionar
        endpoint_entry.bind('<Return>', lambda e: adicionar_endpoint())
        
        # Foco no campo de entrada
        endpoint_entry.focus_set()
    
    def atualizar_info_filtros(self):
        """Atualiza informações dos filtros na aba de configurações."""
        if not hasattr(self, 'filtros_info_text'):
            return
        
        import json
        
        self.filtros_info_text.config(state="normal")
        self.filtros_info_text.delete(1.0, tk.END)
        
        info_text = "🔧 STATUS DOS FILTROS\n"
        info_text += "=" * 40 + "\n\n"
        
        # Filtros Gerais (KACE/BitDefender)
        try:
            if os.path.exists('config/filtros_kace.json'):
                with open('config/filtros_kace.json', 'r', encoding='utf-8') as f:
                    filtros_gerais = json.load(f)
                info_text += f"🔍 FILTROS GERAIS (KACE/BITDEFENDER):\n"
                info_text += f"   • {len(filtros_gerais)} filtros configurados\n"
                info_text += f"   • Filtros: {', '.join(filtros_gerais)}\n\n"
            else:
                info_text += f"🔍 FILTROS GERAIS (KACE/BITDEFENDER):\n"
                info_text += f"   • Nenhum filtro configurado\n\n"
        except:
            info_text += f"🔍 FILTROS GERAIS (KACE/BITDEFENDER):\n"
            info_text += f"   • Erro ao carregar filtros\n\n"
        
        # Endpoints para excluir
        try:
            if os.path.exists('config/endpoints_excluir.json'):
                with open('config/endpoints_excluir.json', 'r', encoding='utf-8') as f:
                    endpoints_excluir = json.load(f)
                info_text += f"🚫 ENDPOINTS PARA EXCLUIR:\n"
                info_text += f"   • {len(endpoints_excluir)} endpoints configurados\n"
                if endpoints_excluir:
                    info_text += f"   • Endpoints: {', '.join(endpoints_excluir[:5])}{'...' if len(endpoints_excluir) > 5 else ''}\n\n"
                else:
                    info_text += "\n"
            else:
                info_text += f"🚫 ENDPOINTS PARA EXCLUIR:\n"
                info_text += f"   • Nenhum endpoint configurado\n\n"
        except:
            info_text += f"🚫 ENDPOINTS PARA EXCLUIR:\n"
            info_text += f"   • Erro ao carregar endpoints\n\n"
        
        # Scripts Disponíveis
        info_text += f"📋 SCRIPTS DISPONÍVEIS:\n"
        info_text += f"   • Rotina: {len(self.scripts_rotina)} scripts\n"
        info_text += f"   • Gerais: {len(self.scripts_gerais)} scripts\n"
        info_text += f"   • Total: {len(self.scripts_disponiveis)} scripts\n\n"
        
        info_text += "📝 COMO USAR:\n"
        info_text += "   1. Clique nos botões para configurar filtros\n"
        info_text += "   2. Marque/desmarque filtros desejados\n"
        info_text += "   3. Salve as configurações\n"
        info_text += "   4. Filtros são aplicados automaticamente\n\n"
        
        info_text += "ℹ️ OBSERVAÇÕES:\n"
        info_text += "   • Filtros Gerais: aplicados tanto ao KACE quanto ao BitDefender\n"
        info_text += "   • Endpoints Excluir: apenas para análise 'Endpoints sem KACE'\n"
        info_text += "   • Busca é case-insensitive (não diferencia maiúsculas)\n"
        info_text += "   • Filtros excluem máquinas/endpoints dos relatórios\n"
        info_text += "   • Configurações são salvas automaticamente\n"
        
        self.filtros_info_text.insert(tk.END, info_text)
        self.filtros_info_text.config(state="disabled")
    
    def get_min_tentativas_urls(self):
        """Retorna o valor mínimo de tentativas de URLs configurado."""
        return self.config.get('min_tentativas_urls', 30)
    


if __name__ == "__main__":
    registrar_info("Aplicação iniciada")
    root = tk.Tk()
    app = App(root)
    root.mainloop()
    registrar_info("Aplicação encerrada")