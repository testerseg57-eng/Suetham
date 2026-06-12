# -*- coding: utf-8 -*-
"""
Sistema de Logging - BitDefender Report Analyzer
Registra erros categorizados com códigos, exibe na tela e salva em arquivo.
"""

import logging
import os
from logging.handlers import RotatingFileHandler
from datetime import datetime

# Diretório de logs recomendado: dentro do projeto, pasta dedicada
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
LOG_FILE = os.path.join(LOG_DIR, "analisador.log")

# Catálogo de erros conhecidos com código, categoria e solução
CATALOGO_ERROS = {
    "E001": {
        "titulo": "Dependências ausentes",
        "categoria": "Ambiente",
        "solucao": "Execute o arquivo 'dependencias.bat' para instalar as dependências faltantes."
    },
    "E002": {
        "titulo": "Arquivo CSV não encontrado",
        "categoria": "Arquivo",
        "solucao": "Verifique se o arquivo CSV existe e se o caminho está correto."
    },
    "E003": {
        "titulo": "Arquivo CSV vazio ou inválido",
        "categoria": "Arquivo",
        "solucao": "Verifique se o arquivo CSV contém dados e está no formato correto (separado por vírgula)."
    },
    "E004": {
        "titulo": "Problema de codificação do arquivo",
        "categoria": "Arquivo",
        "solucao": "Salve o arquivo CSV com codificação UTF-8 ou UTF-8-BOM e tente novamente."
    },
    "E005": {
        "titulo": "Coluna obrigatória não encontrada",
        "categoria": "Dados",
        "solucao": "Verifique se o relatório exportado do BitDefender contém todas as colunas necessárias."
    },
    "E006": {
        "titulo": "Erro ao salvar arquivo Excel",
        "categoria": "Arquivo",
        "solucao": "Feche o arquivo Excel se estiver aberto e verifique se há permissão de escrita na pasta 'relatorios_gerados'."
    },
    "E007": {
        "titulo": "Erro ao carregar script de análise",
        "categoria": "Script",
        "solucao": "Verifique se o arquivo de script está correto e não contém erros de sintaxe."
    },
    "E008": {
        "titulo": "Erro ao carregar configurações",
        "categoria": "Configuração",
        "solucao": "Verifique se o arquivo 'config.txt' existe e está no formato correto (chave=valor)."
    },
    "E009": {
        "titulo": "Erro ao carregar arquivo JSON de configuração",
        "categoria": "Configuração",
        "solucao": "Verifique se os arquivos JSON na pasta 'config/' estão com formato válido."
    },
    "E010": {
        "titulo": "Erro inesperado na análise",
        "categoria": "Sistema",
        "solucao": "Consulte o arquivo de log em 'logs/analisador.log' para mais detalhes e contate o suporte."
    },
}


def _garantir_diretorio_log():
    """Cria o diretório de logs se não existir."""
    os.makedirs(LOG_DIR, exist_ok=True)


def _configurar_logger():
    """Configura e retorna o logger principal da aplicação."""
    _garantir_diretorio_log()

    logger = logging.getLogger("analisador")

    if logger.handlers:
        return logger  # Já configurado, evita duplicar handlers

    logger.setLevel(logging.DEBUG)

    # Formato padrão das mensagens
    fmt = logging.Formatter(
        fmt="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%d/%m/%Y %H:%M:%S"
    )

    # Handler de arquivo com rotação (máx 5MB, 3 backups)
    file_handler = RotatingFileHandler(
        LOG_FILE, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(fmt)

    # Handler de console (exibe na tela)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(fmt)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


# Logger global da aplicação
logger = _configurar_logger()


def registrar_erro(codigo: str, detalhe: str = "", exc: Exception = None):
    """
    Registra um erro categorizado com código, exibe na tela e salva no log.

    Args:
        codigo: Código do erro (ex: 'E001'). Deve existir no CATALOGO_ERROS.
        detalhe: Informação adicional sobre o contexto do erro.
        exc: Exceção Python capturada (opcional).
    """
    info = CATALOGO_ERROS.get(codigo, {
        "titulo": "Erro desconhecido",
        "categoria": "Desconhecido",
        "solucao": "Consulte o arquivo de log para mais detalhes."
    })

    mensagem = (
        f"\n{'='*55}\n"
        f"  Erro {codigo} — {info['titulo']}\n"
        f"  Categoria : {info['categoria']}\n"
        f"  Solução   : {info['solucao']}\n"
    )

    if detalhe:
        mensagem += f"  Detalhe   : {detalhe}\n"

    if exc:
        mensagem += f"  Exceção   : {type(exc).__name__}: {exc}\n"

    mensagem += f"{'='*55}"

    logger.error(mensagem, exc_info=(exc is not None))


def registrar_aviso(mensagem: str):
    """Registra um aviso (WARNING) no log e na tela."""
    logger.warning(mensagem)


def registrar_info(mensagem: str):
    """Registra uma informação (INFO) no log e na tela."""
    logger.info(mensagem)


def registrar_debug(mensagem: str):
    """Registra uma mensagem de debug (apenas no arquivo de log)."""
    logger.debug(mensagem)


def obter_caminho_log() -> str:
    """Retorna o caminho absoluto do arquivo de log."""
    return LOG_FILE
