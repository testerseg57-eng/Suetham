# --- CONTRATO DO PLUGIN (OBRIGATÓRIO) ---
NOME_ANALISE = "Análise KACE com Filtros"
# -----------------------------------------

import pandas as pd
import tkinter as tk
from tkinter import simpledialog, messagebox
import os
import json
from datetime import datetime, timedelta

def carregar_filtros():
    """Carrega filtros salvos do arquivo."""
    try:
        if os.path.exists('config/filtros_kace.json'):
            with open('config/filtros_kace.json', 'r', encoding='utf-8') as f:
                return json.load(f)
    except:
        pass
    return ['BWX']  # Filtro padrão

def salvar_filtros(filtros):
    """Salva filtros no arquivo."""
    try:
        with open('config/filtros_kace.json', 'w', encoding='utf-8') as f:
            json.dump(filtros, f, ensure_ascii=False, indent=2)
    except:
        pass

def solicitar_filtros(df):
    """Solicita filtros ao usuário com interface de checkboxes baseada nas colunas."""
    
    # Analisa valores únicos das colunas principais para sugerir filtros
    filtros_sugeridos = set()
    
    # Coluna principal: Nome do sistema
    if 'Nome do sistema' in df.columns:
        nomes = df['Nome do sistema'].dropna().astype(str)
        # Extrai palavras comuns que podem ser filtros
        for nome in nomes:
            palavras = nome.upper().split()
            for palavra in palavras:
                if len(palavra) >= 3 and palavra.isalpha():
                    # Adiciona palavras que aparecem em múltiplas máquinas
                    if len(nomes[nomes.str.contains(palavra, case=False, na=False)]) >= 2:
                        filtros_sugeridos.add(palavra)
    
    # Adiciona filtros comuns conhecidos
    filtros_comuns = ['BWX', 'TEST', 'TEMP', 'DEV', 'BACKUP', 'OLD', 'DESATIVADO']
    for filtro in filtros_comuns:
        if 'Nome do sistema' in df.columns:
            if len(df[df['Nome do sistema'].str.contains(filtro, case=False, na=False)]) > 0:
                filtros_sugeridos.add(filtro)
    
    # Limita a 15 sugestões mais relevantes
    filtros_sugeridos = sorted(list(filtros_sugeridos))[:15]
    
    # Cria janela de seleção
    root = tk.Tk()
    root.title("🔍 Configurar Filtros de Exclusão")
    root.geometry("500x600")
    root.resizable(True, True)
    
    # Centraliza janela
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (500 // 2)
    y = (root.winfo_screenheight() // 2) - (600 // 2)
    root.geometry(f"500x600+{x}+{y}")
    
    # Frame principal
    main_frame = tk.Frame(root, padx=20, pady=20)
    main_frame.pack(fill="both", expand=True)
    
    # Título
    title_label = tk.Label(main_frame, text="🔍 Selecione os Filtros de Exclusão", 
                          font=('Arial', 14, 'bold'))
    title_label.pack(pady=(0, 15))
    
    # Explicação
    info_label = tk.Label(main_frame, 
                         text="Marque os textos que devem ser EXCLUÍDOS dos nomes das máquinas:",
                         font=('Arial', 10), wraplength=450, justify="left")
    info_label.pack(pady=(0, 10))
    
    # Frame com scroll para checkboxes
    canvas = tk.Canvas(main_frame, height=300)
    scrollbar = tk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas)
    
    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )
    
    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    
    # Variáveis dos checkboxes
    checkbox_vars = {}
    
    # Checkboxes para filtros sugeridos
    if filtros_sugeridos:
        tk.Label(scrollable_frame, text="📋 Filtros Sugeridos (baseado nos dados):", 
                font=('Arial', 11, 'bold'), fg="#2980b9").pack(anchor="w", pady=(5, 5))
        
        for filtro in filtros_sugeridos:
            var = tk.BooleanVar()
            # Marca BWX como padrão
            if filtro == 'BWX':
                var.set(True)
            
            checkbox_vars[filtro] = var
            
            # Conta quantas máquinas seriam afetadas
            count = len(df[df['Nome do sistema'].str.contains(filtro, case=False, na=False)])
            
            cb = tk.Checkbutton(scrollable_frame, 
                               text=f"{filtro} ({count} máquinas)",
                               variable=var, font=('Arial', 10))
            cb.pack(anchor="w", padx=10, pady=2)
    
    # Separador
    tk.Label(scrollable_frame, text="", font=('Arial', 6)).pack(pady=5)
    
    # Campo para filtro customizado
    tk.Label(scrollable_frame, text="✏️ Filtro Personalizado:", 
            font=('Arial', 11, 'bold'), fg="#27ae60").pack(anchor="w", pady=(5, 5))
    
    custom_frame = tk.Frame(scrollable_frame)
    custom_frame.pack(fill="x", padx=10, pady=5)
    
    custom_entry = tk.Entry(custom_frame, font=('Arial', 10), width=30)
    custom_entry.pack(side="left", fill="x", expand=True)
    
    def add_custom():
        custom_text = custom_entry.get().strip()
        if custom_text and custom_text not in checkbox_vars:
            var = tk.BooleanVar(value=True)
            checkbox_vars[custom_text] = var
            
            count = len(df[df['Nome do sistema'].str.contains(custom_text, case=False, na=False)])
            
            cb = tk.Checkbutton(scrollable_frame, 
                               text=f"{custom_text} ({count} máquinas)",
                               variable=var, font=('Arial', 10), fg="#27ae60")
            cb.pack(anchor="w", padx=10, pady=2)
            
            custom_entry.delete(0, tk.END)
            canvas.update_idletasks()
            canvas.configure(scrollregion=canvas.bbox("all"))
    
    add_btn = tk.Button(custom_frame, text="➕ Adicionar", command=add_custom,
                       font=('Arial', 9), bg="#27ae60", fg="white")
    add_btn.pack(side="right", padx=(5, 0))
    
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    
    # Botões
    btn_frame = tk.Frame(main_frame)
    btn_frame.pack(fill="x", pady=(15, 0))
    
    filtros_selecionados = []
    
    def confirmar():
        nonlocal filtros_selecionados
        filtros_selecionados = [filtro for filtro, var in checkbox_vars.items() if var.get()]
        root.quit()
        root.destroy()
    
    def cancelar():
        nonlocal filtros_selecionados
        filtros_selecionados = []
        root.quit()
        root.destroy()
    
    tk.Button(btn_frame, text="✅ Confirmar", command=confirmar,
             font=('Arial', 10), bg="#2ecc71", fg="white", padx=20, pady=8).pack(side="left")
    
    tk.Button(btn_frame, text="❌ Cancelar", command=cancelar,
             font=('Arial', 10), bg="#e74c3c", fg="white", padx=20, pady=8).pack(side="right")
    
    # Bind Enter no campo customizado
    custom_entry.bind('<Return>', lambda e: add_custom())
    
    root.mainloop()
    
    return filtros_selecionados

def analisar(df):
    """
    Analisa dados do KACE aplicando filtros customizáveis de exclusão.
    """
    
    try:
        # Verifica se é arquivo KACE
        if 'Nome do sistema' not in df.columns:
            return "❌ ERRO: Este não é um arquivo KACE válido\n\n🔍 O arquivo deve conter a coluna 'Nome do sistema'"
        
        # Carrega filtros salvos
        filtros_exclusao = carregar_filtros()
        
        # Usa filtros configurados na interface
        
        if not filtros_exclusao:
            return "❌ ERRO: Nenhum filtro foi configurado."
        
        # SEM FILTRO DE DATA - usa todos os dados
        df_filtrado = df.copy()
        maquinas_removidas_data = 0  # Não remove por data
        
        # APLICA FILTROS DE EXCLUSÃO
        maquinas_removidas_filtros = {}
        for filtro in filtros_exclusao:
            if 'Nome do sistema' in df_filtrado.columns:
                maquinas_com_filtro = df_filtrado[df_filtrado['Nome do sistema'].str.contains(filtro, case=False, na=False)]
                maquinas_removidas_filtros[filtro] = len(maquinas_com_filtro)
                df_filtrado = df_filtrado[~df_filtrado['Nome do sistema'].str.contains(filtro, case=False, na=False)]
        
        # GERA ARQUIVO EXCEL COM MÚLTIPLAS ABAS
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        import sys
        sys.path.append('scripts')
        from excel_helper import salvar_multiplas_abas
        
        dados_abas = {'Dados Filtrados': df_filtrado}
        
        # Aba 2: Resumo por SO
        if 'Nome de SO' in df_filtrado.columns:
            resumo_so = df_filtrado['Nome de SO'].value_counts().reset_index()
            resumo_so.columns = ['Sistema Operacional', 'Quantidade']
            dados_abas['Resumo por SO'] = resumo_so
        
        # Aba 3: Máquinas excluídas
        excluidas_data = []
        for filtro, quantidade in maquinas_removidas_filtros.items():
            if quantidade > 0:
                maquinas_filtro = df[df['Nome do sistema'].str.contains(filtro, case=False, na=False)]
                for _, row in maquinas_filtro.iterrows():
                    excluidas_data.append({
                        'Filtro': filtro,
                        'Nome do sistema': row['Nome do sistema'],
                        'Nome de SO': row.get('Nome de SO', 'N/A'),
                        'Último inventário': row.get('Último inventário', 'N/A')
                    })
        
        if excluidas_data:
            df_excluidas = pd.DataFrame(excluidas_data)
            dados_abas['Máquinas Excluídas'] = df_excluidas
        
        arquivo_final = salvar_multiplas_abas(
            dados_abas,
            f"kace_filtrado_{timestamp}",
            "relatorios_gerados/kace_filtros"
        )
        
        # RESULTADO
        resultado = "🔍 ANÁLISE KACE COM FILTROS\n"
        resultado += "=" * 40 + "\n\n"
        resultado += f"📊 RESUMO:\n"
        resultado += f"   • Total original: {len(df)} máquinas\n"
        resultado += f"   • Após filtros: {len(df_filtrado)} máquinas\n"
        resultado += f"   • Máquinas excluídas: {len(df) - len(df_filtrado)}\n\n"
        
        resultado += f"🗓️ Filtros aplicados:\n"
        resultado += f"   • Data: SEM filtro (usa todos os dados)\n"
        
        for filtro, quantidade in maquinas_removidas_filtros.items():
            if quantidade > 0:
                resultado += f"   • '{filtro}': {quantidade} máquinas\n"
        resultado += "\n"
        
        abas_geradas = ['Dados Filtrados']
        if 'Nome de SO' in df_filtrado.columns:
            abas_geradas.append('Resumo por SO')
        if excluidas_data:
            abas_geradas.append('Máquinas Excluídas')
        
        resultado += f"💾 ARQUIVO GERADO:\n   • {arquivo_final}\n"
        resultado += f"     Abas: {', '.join(abas_geradas)}\n\n"
        
        # Resumo por SO
        if 'Nome de SO' in df_filtrado.columns:
            resultado += f"🖥️ SISTEMAS OPERACIONAIS (TOP 5):\n"
            resumo_so = df_filtrado['Nome de SO'].value_counts().head(5)
            for so, quantidade in resumo_so.items():
                resultado += f"   • {so}: {quantidade} máquinas\n"
            resultado += "\n"
        
        # Máquinas filtradas (amostra)
        if len(df_filtrado) > 0:
            resultado += f"✅ MÁQUINAS VÁLIDAS (TOP 10):\n"
            for _, row in df_filtrado.head(10).iterrows():
                nome = row['Nome do sistema']
                so = row.get('Nome de SO', 'N/A')
                resultado += f"   • {nome} - {so}\n"
            if len(df_filtrado) > 10:
                resultado += f"   ... e mais {len(df_filtrado) - 10} máquinas\n"
        
        resultado += f"\n📋 Análise concluída em {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n"
        
        return resultado
        
    except Exception as e:
        return f"❌ ERRO: {str(e)}"