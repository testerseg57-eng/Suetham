# Helper para gerar arquivos Excel com múltiplas abas
import pandas as pd
import os

def salvar_multiplas_abas(dados_abas, nome_arquivo, pasta_destino):
    """
    Salva múltiplos DataFrames em um único arquivo Excel com abas separadas.
    
    Args:
        dados_abas: dict com formato {'nome_aba': dataframe}
        nome_arquivo: nome base do arquivo (sem extensão)
        pasta_destino: pasta onde salvar o arquivo
    
    Returns:
        str: caminho do arquivo gerado
    """
    # Sanitiza nome do arquivo
    nome_arquivo_limpo = "".join(c for c in nome_arquivo if c.isalnum() or c in (' ', '-', '_')).rstrip()
    if not nome_arquivo_limpo:
        nome_arquivo_limpo = "arquivo"
    
    # Sanitiza pasta de destino
    pasta_destino_abs = os.path.abspath(pasta_destino)
    os.makedirs(pasta_destino_abs, exist_ok=True)
    
    try:
        arquivo_final = os.path.join(pasta_destino_abs, f"{nome_arquivo_limpo}.xlsx")
        
        with pd.ExcelWriter(arquivo_final, engine='openpyxl') as writer:
            for nome_aba, df in dados_abas.items():
                # Limita nome da aba a 31 caracteres (limite do Excel)
                nome_aba_limpo = nome_aba[:31]
                df.to_excel(writer, sheet_name=nome_aba_limpo, index=False)
        
        return arquivo_final
        
    except ImportError:
        # Fallback para CSV se openpyxl não estiver disponível
        arquivo_final = os.path.join(pasta_destino_abs, f"{nome_arquivo_limpo}.csv")
        # Salva apenas o primeiro DataFrame como CSV
        primeiro_df = list(dados_abas.values())[0]
        primeiro_df.to_csv(arquivo_final, index=False, encoding='utf-8-sig')
        return arquivo_final
    except (OSError, PermissionError) as e:
        raise IOError(f"Erro ao salvar arquivo: {e}")
    except Exception as e:
        raise RuntimeError(f"Erro inesperado ao salvar arquivo: {e}")