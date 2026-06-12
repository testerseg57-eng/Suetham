# -*- coding: utf-8 -*-
"""
Detector Inteligente de Colunas - BitDefender Report Analyzer
Detecta automaticamente colunas mesmo quando BitDefender muda nomes
"""

def detectar_coluna_processo(df):
    """Detecta coluna de processo com diferentes nomes possíveis."""
    candidatos = [
        'Processo', 'Process', 'Application', 'App', 'Aplicativo',
        'Nome do Processo', 'Process Name', 'Executable', 'Executável'
    ]
    
    for coluna in df.columns:
        # Busca exata
        if coluna in candidatos:
            return coluna
        
        # Busca parcial (case insensitive)
        for candidato in candidatos:
            if candidato.lower() in coluna.lower():
                return coluna
    
    return None

def detectar_coluna_caminho(df):
    """Detecta coluna de caminho com diferentes nomes possíveis."""
    candidatos = [
        'Caminho', 'Path', 'File Path', 'Caminho do Arquivo',
        'Full Path', 'Directory', 'Diretório', 'Location'
    ]
    
    for coluna in df.columns:
        # Busca exata
        if coluna in candidatos:
            return coluna
        
        # Busca parcial (case insensitive)
        for candidato in candidatos:
            if candidato.lower() in coluna.lower():
                return coluna
    
    return None

def detectar_coluna_endpoint(df):
    """Detecta coluna de nome do endpoint."""
    candidatos = [
        'Nome do Endpoint', 'Endpoint Name', 'Computer Name', 
        'Machine Name', 'Host Name', 'Hostname', 'Nome da Máquina'
    ]
    
    for coluna in df.columns:
        if coluna in candidatos:
            return coluna
        for candidato in candidatos:
            if candidato.lower() in coluna.lower():
                return coluna
    
    return None

def detectar_coluna_ip(df):
    """Detecta coluna de IP."""
    candidatos = ['IP', 'IP Address', 'Endereço IP', 'Address']
    
    for coluna in df.columns:
        if coluna in candidatos:
            return coluna
        for candidato in candidatos:
            if candidato.lower() in coluna.lower():
                return coluna
    
    return None

def detectar_coluna_data(df):
    """Detecta coluna de data/timestamp."""
    candidatos = [
        'Data', 'Date', 'Timestamp', 'Time', 'Ultimo Bloqueio',
        'Last Block', 'Data do Evento', 'Event Date'
    ]
    
    for coluna in df.columns:
        if coluna in candidatos:
            return coluna
        for candidato in candidatos:
            if candidato.lower() in coluna.lower():
                return coluna
    
    return None

def detectar_colunas_identificacao(df):
    """Detecta todas as colunas de identificação (não são módulos)."""
    tipos_identificacao = [
        'nome', 'name', 'ip', 'address', 'sistema', 'system', 'os',
        'fqdn', 'domain', 'modo', 'mode', 'versão', 'version',
        'data', 'date', 'time', 'timestamp', 'status', 'estado'
    ]
    
    colunas_identificacao = []
    
    for coluna in df.columns:
        coluna_lower = coluna.lower()
        for tipo in tipos_identificacao:
            if tipo in coluna_lower:
                colunas_identificacao.append(coluna)
                break
    
    return colunas_identificacao

def validar_deteccao(df, coluna_detectada, tipo_esperado):
    """Valida se a coluna detectada realmente contém o tipo de dado esperado."""
    if not coluna_detectada or coluna_detectada not in df.columns:
        return False
    
    # Pega amostra dos dados (primeiras 10 linhas não-nulas)
    amostra = df[coluna_detectada].dropna().head(10)
    
    if tipo_esperado == 'processo':
        # Processo deve ter extensões como .exe, .dll, etc.
        return any('.exe' in str(val).lower() or '.dll' in str(val).lower() 
                  for val in amostra)
    
    elif tipo_esperado == 'caminho':
        # Caminho deve ter barras / ou \
        return any('\\' in str(val) or '/' in str(val) for val in amostra)
    
    elif tipo_esperado == 'ip':
        # IP deve ter formato x.x.x.x
        import re
        ip_pattern = r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}'
        return any(re.match(ip_pattern, str(val)) for val in amostra)
    
    return True

def relatorio_deteccao(df):
    """Gera relatório das colunas detectadas."""
    relatorio = "🔍 DETECÇÃO AUTOMÁTICA DE COLUNAS\n"
    relatorio += "=" * 40 + "\n\n"
    
    deteccoes = {
        'Processo': detectar_coluna_processo(df),
        'Caminho': detectar_coluna_caminho(df),
        'Endpoint': detectar_coluna_endpoint(df),
        'IP': detectar_coluna_ip(df),
        'Data': detectar_coluna_data(df)
    }
    
    for tipo, coluna in deteccoes.items():
        if coluna:
            relatorio += f"✅ {tipo}: '{coluna}'\n"
        else:
            relatorio += f"❌ {tipo}: Não detectado\n"
    
    relatorio += f"\n📊 Total de colunas: {len(df.columns)}\n"
    relatorio += f"🔍 Colunas de identificação: {len(detectar_colunas_identificacao(df))}\n"
    
    return relatorio