# -*- coding: utf-8 -*-
"""
Configurações do BitDefender Report Analyzer (Sheila)

Este arquivo contém as configurações principais do sistema.
Modifique conforme necessário para personalizar o comportamento.
"""

# Configurações da Interface
INTERFACE = {
    'titulo': 'Analisador de Relatórios BitDefender (Sheila)',
    'largura': 1000,
    'altura': 700,
    'largura_minima': 900,
    'altura_minima': 600,
    'tema': 'escuro'
}

# Configurações de Arquivos
ARQUIVOS = {
    'pasta_scripts': 'scripts',
    'pasta_relatorios': 'relatorios_gerados',
    'pasta_dados_teste': 'dados para teste',
    'max_arquivos_listados': 10,
    'encodings_suportados': ['utf-8-sig', 'utf-8', 'latin1', 'cp1252']
}

# Configurações de Análise
ANALISE = {
    'scripts_dois_arquivos': ['Comparação', 'Máquinas sem BitDefender', 'Endpoints sem KACE'],
    'timeout_analise': 300,
    'auto_abrir_pasta': True,
    'auto_salvar_xlsx': True
}

# Configurações de Logs
LOGS = {
    'nivel': 'INFO',
    'arquivo_log': 'analisador.log',
    'max_tamanho_mb': 10,
    'backup_count': 5
}

# Mensagens da Interface
MENSAGENS = {
    'arquivo_nao_selecionado': 'Por favor, selecione um arquivo CSV primeiro.',
    'segundo_arquivo_necessario': 'Este tipo de análise requer dois arquivos.',
    'analise_concluida': 'Análise concluída com sucesso!',
    'erro_leitura': 'Erro ao ler o arquivo. Verifique o formato.',
    'confirmacao_limpeza': 'Deseja excluir todos os relatórios gerados?'
}

# Configurações Avançadas
AVANCADO = {
    'debug_mode': False,
    'mostrar_tempo_execucao': True,
    'backup_automatico': False,
    'verificar_atualizacoes': False
}