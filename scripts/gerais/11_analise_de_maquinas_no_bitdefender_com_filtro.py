# --- CONTRATO DO PLUGIN (OBRIGATÓRIO) ---
NOME_ANALISE = "Análise BitDefender com Filtros"
# -----------------------------------------

import pandas as pd
import tkinter as tk
from tkinter import simpledialog, messagebox
import os
import json
from datetime import datetime, timedelta

def carregar_filtros():
    """Carrega filtros salvos do arquivo (mesmo arquivo do KACE)."""
    try:
        if os.path.exists('config/filtros_kace.json'):
            with open('config/filtros_kace.json', 'r', encoding='utf-8') as f:
                return json.load(f)
    except:
        pass
    return ['BWX']  # Filtro padrão

def salvar_filtros(filtros):
    """Salva filtros no arquivo (mesmo arquivo do KACE)."""
    try:
        with open('config/filtros_kace.json', 'w', encoding='utf-8') as f:
            json.dump(filtros, f, ensure_ascii=False, indent=2)
    except:
        pass

def solicitar_filtros(df):
    """Solicita filtros ao usuário com interface de checkboxes baseada nas colunas."""
    
    # Analisa valores únicos das colunas principais para sugerir filtros
    filtros_sugeridos = set()
    
    # Coluna principal: Nome do Endpoint
    if 'Nome do Endpoint' in df.columns:
        nomes = df['Nome do Endpoint'].dropna().astype(str)
        # Extrai palavras comuns que podem ser filtros
        for nome in nomes:
            palavras = nome.upper().split()
            for palavra in palavras:
                if len(palavra) >= 3 and palavra.isalpha():
                    # Adiciona palavras que aparecem em múltiplos endpoints
                    if len(nomes[nomes.str.contains(palavra, case=False, na=False)]) >= 2:
                        filtros_sugeridos.add(palavra)
    
    # Adiciona filtros comuns conhecidos
    filtros_comuns = ['BWX', 'TEST', 'TEMP', 'DEV', 'BACKUP', 'OLD', 'DESATIVADO']
    for filtro in filtros_comuns:
        if 'Nome do Endpoint' in df.columns:
            if len(df[df['Nome do Endpoint'].str.contains(filtro, case=False, na=False)]) > 0:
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
                         text="Marque os textos que devem ser EXCLUÍDOS dos nomes dos endpoints:",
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
            
            # Conta quantos endpoints seriam afetados
            count = len(df[df['Nome do Endpoint'].str.contains(filtro, case=False, na=False)])
            
            cb = tk.Checkbutton(scrollable_frame, 
                               text=f"{filtro} ({count} endpoints)",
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
            
            count = len(df[df['Nome do Endpoint'].str.contains(custom_text, case=False, na=False)])
            
            cb = tk.Checkbutton(scrollable_frame, 
                               text=f"{custom_text} ({count} endpoints)",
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
    Analisa dados do BitDefender aplicando filtros customizáveis de exclusão.
    """
    
    try:
        # Verifica se é arquivo BitDefender
        if 'Nome do Endpoint' not in df.columns:
            return "❌ ERRO: Este não é um arquivo BitDefender válido\n\n🔍 O arquivo deve conter a coluna 'Nome do Endpoint'"
        
        # Carrega filtros salvos
        filtros_exclusao = carregar_filtros()
        
        # Usa filtros configurados na interface
        
        if not filtros_exclusao:
            return "❌ ERRO: Nenhum filtro foi configurado."
        
        # SEM FILTRO DE DATA - usa todos os dados
        df_filtrado = df.copy()
        endpoints_removidos_data = 0  # Não remove por data
        
        # APLICA FILTROS DE EXCLUSÃO
        endpoints_removidos_filtros = {}
        for filtro in filtros_exclusao:
            if 'Nome do Endpoint' in df_filtrado.columns:
                endpoints_com_filtro = df_filtrado[df_filtrado['Nome do Endpoint'].str.contains(filtro, case=False, na=False)]
                endpoints_removidos_filtros[filtro] = len(endpoints_com_filtro)
                df_filtrado = df_filtrado[~df_filtrado['Nome do Endpoint'].str.contains(filtro, case=False, na=False)]
        
        # GERA ARQUIVO EXCEL COM MÚLTIPLAS ABAS
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        import sys
        sys.path.append('scripts')
        from excel_helper import salvar_multiplas_abas
        
        dados_abas = {'Dados Filtrados': df_filtrado}
        
        # Aba 2: Resumo por SO
        if 'Versão do sistema operacional' in df_filtrado.columns:
            resumo_so = df_filtrado['Versão do sistema operacional'].value_counts().reset_index()
            resumo_so.columns = ['Sistema Operacional', 'Quantidade']
            dados_abas['Resumo por SO'] = resumo_so
        
        # Aba 3: Resumo por Tipo
        if 'Tipo de endpoint' in df_filtrado.columns:
            resumo_tipo = df_filtrado['Tipo de endpoint'].value_counts().reset_index()
            resumo_tipo.columns = ['Tipo de Endpoint', 'Quantidade']
            dados_abas['Resumo por Tipo'] = resumo_tipo
        
        # Aba 4: Endpoints excluídos
        excluidos_data = []
        for filtro, quantidade in endpoints_removidos_filtros.items():
            if quantidade > 0:
                endpoints_filtro = df[df['Nome do Endpoint'].str.contains(filtro, case=False, na=False)]
                for _, row in endpoints_filtro.iterrows():
                    excluidos_data.append({
                        'Filtro': filtro,
                        'Nome do Endpoint': row['Nome do Endpoint'],
                        'FQDN do Endpoint': row.get('FQDN do Endpoint', 'N/A'),
                        'Versão do sistema operacional': row.get('Versão do sistema operacional', 'N/A'),
                        'Última Visualização': row.get('Última Visualização', 'N/A')
                    })
        
        if excluidos_data:
            df_excluidos = pd.DataFrame(excluidos_data)
            dados_abas['Endpoints Excluídos'] = df_excluidos
        
        arquivo_final = salvar_multiplas_abas(
            dados_abas,
            f"bitdefender_filtrado_{timestamp}",
            "relatorios_gerados/bitdefender_filtros"
        )
        
        # RESULTADO
        resultado = "🛡️ ANÁLISE BITDEFENDER COM FILTROS\n"
        resultado += "=" * 45 + "\n\n"
        resultado += f"📊 RESUMO:\n"
        resultado += f"   • Total original: {len(df)} endpoints\n"
        resultado += f"   • Após filtros: {len(df_filtrado)} endpoints\n"
        resultado += f"   • Endpoints excluídos: {len(df) - len(df_filtrado)}\n\n"
        
        resultado += f"🗓️ Filtros aplicados:\n"
        resultado += f"   • Data: SEM filtro (usa todos os dados)\n"
        
        for filtro, quantidade in endpoints_removidos_filtros.items():
            if quantidade > 0:
                resultado += f"   • '{filtro}': {quantidade} endpoints\n"
        resultado += "\n"
        
        abas_geradas = ['Dados Filtrados']
        if 'Versão do sistema operacional' in df_filtrado.columns:
            abas_geradas.append('Resumo por SO')
        if 'Tipo de endpoint' in df_filtrado.columns:
            abas_geradas.append('Resumo por Tipo')
        if excluidos_data:
            abas_geradas.append('Endpoints Excluídos')
        
        resultado += f"💾 ARQUIVO GERADO:\n   • {arquivo_final}\n"
        resultado += f"     Abas: {', '.join(abas_geradas)}\n\n"
        
        # Resumo por SO
        if 'Versão do sistema operacional' in df_filtrado.columns:
            resultado += f"🖥️ SISTEMAS OPERACIONAIS (TOP 5):\n"
            resumo_so = df_filtrado['Versão do sistema operacional'].value_counts().head(5)
            for so, quantidade in resumo_so.items():
                resultado += f"   • {so}: {quantidade} endpoints\n"
            resultado += "\n"
        
        # Resumo por Tipo
        if 'Tipo de endpoint' in df_filtrado.columns:
            resultado += f"📱 TIPOS DE ENDPOINT (TOP 5):\n"
            resumo_tipo = df_filtrado['Tipo de endpoint'].value_counts().head(5)
            for tipo, quantidade in resumo_tipo.items():
                resultado += f"   • {tipo}: {quantidade} endpoints\n"
            resultado += "\n"
        
        # Endpoints filtrados (amostra)
        if len(df_filtrado) > 0:
            resultado += f"✅ ENDPOINTS VÁLIDOS (TOP 10):\n"
            for _, row in df_filtrado.head(10).iterrows():
                nome = row['Nome do Endpoint']
                so = row.get('Versão do sistema operacional', 'N/A')
                status = row.get('Última Visualização', 'N/A')
                resultado += f"   • {nome} - {so} - {status}\n"
            if len(df_filtrado) > 10:
                resultado += f"   ... e mais {len(df_filtrado) - 10} endpoints\n"
        
        resultado += f"\n📋 Análise concluída em {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n"
        
        return resultado
        
    except Exception as e:
        return f"❌ ERRO: {str(e)}"