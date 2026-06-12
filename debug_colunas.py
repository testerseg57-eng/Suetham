import pandas as pd
import sys

def debug_colunas(arquivo_csv):
    """Debug para verificar nomes das colunas no arquivo CSV"""
    try:
        # Tenta diferentes encodings
        encodings = ['utf-8-sig', 'utf-8', 'latin1', 'cp1252']
        df = None
        
        for encoding in encodings:
            try:
                df = pd.read_csv(arquivo_csv, encoding=encoding, on_bad_lines='skip', sep=',', quotechar='"')
                print(f"✅ Arquivo lido com encoding: {encoding}")
                break
            except:
                continue
        
        if df is None:
            print("❌ Não foi possível ler o arquivo")
            return
        
        print(f"\n📊 INFORMAÇÕES DO ARQUIVO:")
        print(f"   • Total de linhas: {len(df)}")
        print(f"   • Total de colunas: {len(df.columns)}")
        
        print(f"\n📋 TODAS AS COLUNAS ENCONTRADAS:")
        for i, col in enumerate(df.columns, 1):
            print(f"   {i:2d}. '{col}'")
        
        # Verifica colunas específicas que o script procura
        colunas_procuradas = [
            'Nome do Endpoint',
            'FQDN do Endpoint', 
            'Nome da Análise',
            'Tipo de Análise',
            'Recorrência',
            'Análises Bem-Sucedidas',
            'Falhas em Análises',
            'Última verificação bem-sucedida - hora de início'
        ]
        
        print(f"\n🔍 VERIFICAÇÃO DAS COLUNAS NECESSÁRIAS:")
        colunas_encontradas = []
        colunas_nao_encontradas = []
        
        for col in colunas_procuradas:
            if col in df.columns:
                colunas_encontradas.append(col)
                print(f"   ✅ '{col}' - ENCONTRADA")
            else:
                colunas_nao_encontradas.append(col)
                print(f"   ❌ '{col}' - NÃO ENCONTRADA")
        
        print(f"\n📈 RESUMO:")
        print(f"   • Colunas encontradas: {len(colunas_encontradas)}")
        print(f"   • Colunas não encontradas: {len(colunas_nao_encontradas)}")
        
        if colunas_nao_encontradas:
            print(f"\n🔧 SUGESTÕES DE COLUNAS SIMILARES:")
            for col_procurada in colunas_nao_encontradas:
                print(f"\n   Procurando por: '{col_procurada}'")
                # Busca colunas similares
                similares = []
                palavras_chave = col_procurada.lower().split()
                
                for col_existente in df.columns:
                    col_lower = col_existente.lower()
                    # Verifica se contém alguma palavra-chave
                    for palavra in palavras_chave:
                        if palavra in col_lower and col_existente not in similares:
                            similares.append(col_existente)
                
                if similares:
                    for similar in similares:
                        print(f"     💡 Possível: '{similar}'")
                else:
                    print(f"     ❓ Nenhuma coluna similar encontrada")
        
        # Mostra algumas linhas de exemplo se houver dados
        if len(df) > 0:
            print(f"\n📄 EXEMPLO DE DADOS (primeiras 3 linhas):")
            for i in range(min(3, len(df))):
                print(f"\n   Linha {i+1}:")
                for col in df.columns[:8]:  # Mostra apenas as primeiras 8 colunas
                    valor = str(df.iloc[i][col])[:50]  # Limita a 50 caracteres
                    print(f"     {col}: {valor}")
                if len(df.columns) > 8:
                    print(f"     ... e mais {len(df.columns) - 8} colunas")
        
    except Exception as e:
        print(f"❌ Erro ao processar arquivo: {e}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python debug_colunas.py <caminho_do_arquivo.csv>")
        sys.exit(1)
    
    arquivo = sys.argv[1]
    debug_colunas(arquivo)