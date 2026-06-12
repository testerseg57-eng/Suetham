# -*- coding: utf-8 -*-
"""
Helper para acessar configurações do sistema nos scripts
"""

def get_config():
    """Carrega configurações do arquivo config.txt"""
    config = {
        'min_tentativas_urls': 30,  # Valor padrão
    }
    
    try:
        with open('config.txt', 'r', encoding='utf-8') as f:
            for linha in f:
                if '=' in linha and not linha.strip().startswith('#'):
                    chave, valor = linha.strip().split('=', 1)
                    if chave == 'min_tentativas_urls':
                        config[chave] = int(valor)
    except FileNotFoundError:
        pass  # Usa valores padrão se arquivo não existir
    except (IOError, ValueError) as e:
        print(f"Erro ao carregar configurações: {e}")
    except Exception as e:
        print(f"Erro inesperado ao carregar configurações: {e}")
    
    return config