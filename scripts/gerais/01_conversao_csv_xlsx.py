# -*- coding: utf-8 -*-
# PLUGIN PARA O ANALISADOR GRÁFICO
# Finalidade: Converte arquivos CSV para Excel (XLSX)
# Suporta múltiplas tabelas com diferentes números de colunas

# --- CONTRATO DO PLUGIN (OBRIGATÓRIO) ---
NOME_ANALISE = "Conversão CSV para XLSX (NECESSITA REVISÃO)"
# -----------------------------------------

import pandas as pd
import os
from datetime import datetime
import sys
import csv
from io import StringIO
sys.path.append('scripts')
from excel_helper import salvar_multiplas_abas

def analisar(df):
    """Converte CSV para Excel, detectando automaticamente múltiplas tabelas."""
    """
    Converte CSV para XLSX preservando estrutura completa.
    Detecta múltiplas tabelas com diferentes números de colunas.
    """
    
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        os.makedirs("relatorios_gerados/conversoes", exist_ok=True)
        
        # Obtém caminho do arquivo CSV original (adicionado pelo analisador.py)
        arquivo_csv = getattr(df, '_csv_path', None)
        
        if arquivo_csv and os.path.exists(arquivo_csv):
            # Tenta ler o arquivo com diferentes encodings
            encodings = ['utf-8-sig', 'utf-8', 'latin1', 'cp1252']
            linhas = None
            
            for encoding in encodings:
                try:
                    with open(arquivo_csv, 'r', encoding=encoding) as f:
                        linhas = [linha.rstrip('\n\r') for linha in f.readlines()]
                    break
                except:
                    continue
            
            if not linhas:
                raise Exception("Não foi possível ler o arquivo")
            
            # Detecta múltiplas tabelas: quando o número de colunas muda
            # Exemplo: linha com 4 colunas, depois linha com 8 colunas = 2 tabelas
            indices_cabecalhos = [0]
            num_colunas_anterior = linhas[0].count(',') + 1
            
            for i in range(1, len(linhas)):
                linha = linhas[i].strip()
                if linha:
                    num_colunas = linha.count(',') + 1
                    # Diferença de 2+ colunas indica nova tabela
                    if abs(num_colunas - num_colunas_anterior) >= 2:
                        indices_cabecalhos.append(i)
                        num_colunas_anterior = num_colunas
            
            # Separa o arquivo em blocos (cada bloco = uma tabela)
            tabelas = {}
            for idx, inicio in enumerate(indices_cabecalhos):
                fim = indices_cabecalhos[idx + 1] if idx + 1 < len(indices_cabecalhos) else len(linhas)
                bloco = [l for l in linhas[inicio:fim] if l.strip()]  # Remove linhas vazias
                
                if bloco:
                    try:
                        # Converte bloco de texto em DataFrame
                        df_bloco = pd.read_csv(StringIO('\n'.join(bloco)))
                        if not df_bloco.empty:
                            nome_aba = f"Tabela_{idx+1}"[:31]
                            tabelas[nome_aba] = df_bloco
                    except:
                        pass  # Ignora blocos que não são tabelas válidas
            
            # Se encontrou múltiplas tabelas, salva em abas separadas
            if len(tabelas) > 1:
                arquivo_saida = salvar_multiplas_abas(
                    tabelas,
                    f"convertido_{timestamp}",
                    "relatorios_gerados/conversoes"
                )
                
                resultado = "📊 CONVERSÃO CSV PARA XLSX\n"
                resultado += "=" * 50 + "\n\n"
                resultado += f"✅ Múltiplas tabelas detectadas: {len(tabelas)}\n\n"
                for nome, df_tab in tabelas.items():
                    resultado += f"   • {nome}: {len(df_tab)} linhas x {len(df_tab.columns)} colunas\n"
                resultado += f"\n💾 Arquivo: {os.path.basename(arquivo_saida)}\n"
                resultado += f"📅 Data/hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n\n"
                resultado += "✨ Conversão concluída com sucesso!"
                
                return resultado
        
        # Se não detectou múltiplas tabelas, trata como tabela única
        df_limpo = df.dropna(how='all', axis=1).dropna(how='all', axis=0)  # Remove linhas/colunas vazias
        arquivo_saida = f"relatorios_gerados/conversoes/convertido_{timestamp}.xlsx"
        df_limpo.to_excel(arquivo_saida, index=False, engine='openpyxl')
        
        resultado = "📊 CONVERSÃO CSV PARA XLSX\n"
        resultado += "=" * 50 + "\n\n"
        resultado += f"✅ Tabela única processada\n"
        resultado += f"   • Linhas: {len(df_limpo)}\n"
        resultado += f"   • Colunas: {len(df_limpo.columns)}\n\n"
        resultado += f"💾 Arquivo: {os.path.basename(arquivo_saida)}\n"
        resultado += f"📅 Data/hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n\n"
        resultado += "✨ Conversão concluída com sucesso!"
        
        return resultado
        
    except Exception as e:
        return f"❌ ERRO na conversão: {str(e)}"