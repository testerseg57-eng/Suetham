# --- CONTRATO DO PLUGIN (OBRIGATÓRIO) ---
NOME_ANALISE = "Análise de Endereços MAC Duplicados"
# -----------------------------------------
# Finalidade: Identifica hostnames com o mesmo endereço MAC
# Detecta possíveis conflitos de rede ou máquinas clonadas

import pandas as pd
import os
from datetime import datetime
from collections import defaultdict

def analisar(df):
    """Identifica hostnames que compartilham o mesmo endereço MAC."""
    
    try:
        # Lê o arquivo linha por linha para processar o formato especial
        import pandas as pd
        
        # Obtém o caminho do arquivo original
        arquivo_path = getattr(df, '_csv_path', None)
        if not arquivo_path:
            return "❌ ERRO: Não foi possível obter o caminho do arquivo"
        
        # Lê o arquivo linha por linha
        dados_processados = []
        mac_atual = None
        linhas_esperadas = 0
        linhas_processadas = 0
        
        with open(arquivo_path, 'r', encoding='utf-8-sig') as f:
            linhas = f.readlines()
        
        for linha in linhas[1:]:  # Pula cabeçalho
            linha = linha.strip()
            # Pula linhas vazias, BOM, ou apenas com caracteres especiais
            if not linha or linha.startswith('\ufeff') or linha == '\ufeff' or len(linha.replace('"', '').replace(',', '').strip()) == 0:
                continue
                
            # Verifica se é linha de cabeçalho MAC (ex: "2 linhas: Endereço MAC: 00:BE:43:CB:C6:64")
            if 'linhas: Endereço MAC:' in linha or 'linha: Endereço MAC:' in linha:
                # Extrai o número de linhas esperadas e o endereço MAC
                if 'Endereço MAC: ' in linha:
                    # Extrai número de linhas
                    if 'linhas:' in linha:
                        linhas_esperadas = int(linha.split(' linhas:')[0].strip('"'))
                    elif 'linha:' in linha:
                        linhas_esperadas = 1
                    
                    # Extrai MAC
                    mac_atual = linha.split('Endereço MAC: ')[1].strip('"')
                    linhas_processadas = 0
                continue
            
            # Se é linha de dados de máquina
            if mac_atual and linha.startswith('"') and ',' in linha and linhas_processadas < linhas_esperadas:
                try:
                    # Remove aspas externas e divide por vírgula
                    linha_limpa = linha.strip('"')
                    campos = [campo.strip('"').strip() for campo in linha_limpa.split('","')]
                    
                    # Verifica se todos os campos essenciais estão preenchidos
                    if len(campos) >= 4 and campos[0].strip() and campos[1].strip():
                        dados_processados.append({
                            'hostname': campos[0].strip(),
                            'ip': campos[1].strip(), 
                            'so': campos[2].strip(),
                            'inventario': campos[3].strip(),
                            'mac': mac_atual
                        })
                        linhas_processadas += 1
                except Exception as e:
                    continue  # Pula linhas com erro de parsing
        
        if not dados_processados:
            return "❌ ERRO: Nenhum dado válido encontrado no arquivo"
        
        # Converte para DataFrame
        df_processado = pd.DataFrame(dados_processados)
        
        # Agrupa por endereço MAC
        mac_groups = defaultdict(list)
        
        for _, row in df_processado.iterrows():
            mac = row['mac'].strip().upper()
            hostname = row['hostname'].strip()
            
            mac_groups[mac].append({
                'hostname': hostname,
                'ip': row['ip'],
                'so': row['so'],
                'inventario': row['inventario']
            })
        
        # Identifica MACs com múltiplos hostnames (dual boot real)
        macs_duplicados = []
        
        for mac, hosts in mac_groups.items():
            if len(hosts) > 1:
                # Verifica se são hostnames diferentes (case insensitive)
                hostnames_unicos = list(set([h['hostname'].upper().strip() for h in hosts]))
                
                # Só considera dual boot se tem hostnames REALMENTE diferentes
                if len(hostnames_unicos) > 1:
                    # Identifica sistemas operacionais diferentes
                    sistemas_operacionais = list(set([h['so'].strip() for h in hosts if h['so'].strip()]))
                    
                    macs_duplicados.append({
                        'mac': mac,
                        'hostnames': [h['hostname'] for h in hosts],
                        'hostnames_unicos': hostnames_unicos,
                        'sistemas_operacionais': sistemas_operacionais,
                        'quantidade_hosts': len(hostnames_unicos),
                        'quantidade_sos': len(sistemas_operacionais),
                        'detalhes': hosts,
                        'total_registros': len(hosts)  # Total de registros para este MAC
                    })
        
        # Ordena por quantidade de hostnames (mais problemáticos primeiro)
        macs_duplicados.sort(key=lambda x: x['quantidade_hosts'], reverse=True)
        
        # Gera arquivo Excel
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        os.makedirs("relatorios_gerados/dual_boot", exist_ok=True)
        
        import sys
        sys.path.append('scripts')
        from excel_helper import salvar_multiplas_abas
        
        dados_abas = {'📁 Dados Processados': df_processado}
        
        # Define sistema de cores ANTES de usar
        cores_mac = {}  # Dicionário para mapear MAC -> cor
        cor_atual = 0
        cores_disponiveis = ['🟦', '🟩', '🟨', '🟪', '🟧', '🟥', '⬜', '⬛']  # 8 cores diferentes
        
        # Ordena MACs para consistência de cores
        macs_ordenados = sorted([mac for mac, hosts in mac_groups.items() if len(hosts) > 1])
        
        # Atribui cores para todos os MACs duplicados
        for mac in macs_ordenados:
            cores_mac[mac] = cores_disponiveis[cor_atual % len(cores_disponiveis)]
            cor_atual += 1
        
        # Aba com MACs duplicados (dual boot) - MELHOR VISUALIZAÇÃO
        if macs_duplicados:
            dados_duplicados = []
            for item in macs_duplicados:
                # Usa a cor do MAC
                cor_mac = cores_mac.get(item['mac'], '🔵')  # Cor padrão se não encontrar
                
                for i, detalhe in enumerate(item['detalhes']):
                    outros_hosts = [h for h in item['hostnames_unicos'] if h.upper() != detalhe['hostname'].upper()]
                    
                    # Calcula risco baseado na quantidade de SOs diferentes
                    nivel_risco = 'CRÍTICO' if item['quantidade_sos'] > 2 else 'ALTO' if item['quantidade_sos'] > 1 else 'MÉDIO'
                    
                    dados_duplicados.append({
                        '🎨 Grupo': cor_mac,  # Mesma cor da aba anterior
                        '🚨 Nível de Risco': nivel_risco,
                        '🔍 Endereço MAC': item['mac'],
                        '💻 Hostname Atual': detalhe['hostname'],
                        '🌐 IP': detalhe['ip'],
                        '🖥️ Sistema Operacional': detalhe['so'],
                        '📅 Último Inventário': detalhe['inventario'],
                        '📊 Total Hostnames': item['quantidade_hosts'],
                        '👥 Outros Hostnames': ', '.join(outros_hosts),
                        '🔧 Todos os SOs': ', '.join(item['sistemas_operacionais']),
                        '📍 Posição': f"{i+1}/{len(item['detalhes'])}"
                    })
            
            df_duplicados = pd.DataFrame(dados_duplicados)
            # Ordena por nível de risco, depois por MAC para manter grupos juntos
            df_duplicados = df_duplicados.sort_values(['🚨 Nível de Risco', '🔍 Endereço MAC', '📍 Posição'], ascending=[False, True, True])
            dados_abas['🔄 Dual Boot Detectado'] = df_duplicados
        
        # Aba com TODOS os MACs duplicados (incluindo mesmo hostname) - MELHOR VISUALIZAÇÃO
        macs_todos_duplicados = []
        
        for mac in macs_ordenados:
            hosts = mac_groups[mac]
            
            # Ordena hosts por hostname para melhor visualização
            hosts_ordenados = sorted(hosts, key=lambda x: x['hostname'])
            
            for i, host in enumerate(hosts_ordenados):
                # Determina se é dual boot
                hostnames_unicos = list(set([h['hostname'].upper().strip() for h in hosts]))
                is_dual_boot = len(hostnames_unicos) > 1
                
                # Lista outros hostnames do mesmo MAC
                outros_hostnames = [h['hostname'] for h in hosts if h['hostname'] != host['hostname']]
                
                macs_todos_duplicados.append({
                    '🎨 Grupo': cores_mac[mac],  # Cor visual para agrupar
                    '🔍 Endereço MAC': mac,
                    '💻 Hostname': host['hostname'],
                    '🌐 IP': host['ip'],
                    '🖥️ Sistema Operacional': host['so'],
                    '📅 Último Inventário': host['inventario'],
                    '📊 Total Registros': len(hosts),
                    '⚠️ Tipo': '🔄 DUAL BOOT' if is_dual_boot else '📋 Mesmo Hostname',
                    '👥 Outros Hostnames': ', '.join(outros_hostnames) if outros_hostnames else 'Nenhum',
                    '🎯 Prioridade': 'ALTA' if is_dual_boot else 'MÉDIA',
                    '📍 Posição no Grupo': f"{i+1}/{len(hosts)}"
                })
        
        if macs_todos_duplicados:
            df_todos_duplicados = pd.DataFrame(macs_todos_duplicados)
            # Ordena por tipo (dual boot primeiro) e depois por MAC para manter grupos juntos
            df_todos_duplicados = df_todos_duplicados.sort_values(['🎯 Prioridade', '🔍 Endereço MAC', '📍 Posição no Grupo'], ascending=[False, True, True])
            dados_abas['📋 Todos MACs Duplicados'] = df_todos_duplicados
        
        # Aba com resumo por MAC - DASHBOARD VISUAL
        if macs_duplicados:
            resumo_mac = []
            for item in macs_duplicados:
                # Calcula métricas de risco
                complexidade = 'ALTA' if item['quantidade_hosts'] > 3 else 'MÉDIA' if item['quantidade_hosts'] > 2 else 'BAIXA'
                diversidade_so = 'ALTA' if item['quantidade_sos'] > 2 else 'MÉDIA' if item['quantidade_sos'] > 1 else 'BAIXA'
                
                resumo_mac.append({
                    '🎯 Prioridade': f"P{item['quantidade_hosts']}",
                    '🔍 Endereço MAC': item['mac'],
                    '📊 Qtd Hostnames': item['quantidade_hosts'],
                    '🖥️ Qtd SOs': item['quantidade_sos'],
                    '📈 Complexidade': complexidade,
                    '🔧 Diversidade SO': diversidade_so,
                    '💻 Lista Hostnames': ', '.join(item['hostnames_unicos']),
                    '🖥️ Lista SOs': ', '.join(item['sistemas_operacionais']),
                    '⚠️ Status': '🚨 CRÍTICO' if item['quantidade_hosts'] > 3 else '⚠️ ATENÇÃO'
                })
            
            df_resumo = pd.DataFrame(resumo_mac)
            # Ordena por quantidade de hostnames (mais críticos primeiro)
            df_resumo = df_resumo.sort_values('📊 Qtd Hostnames', ascending=False)
            dados_abas['📊 Dashboard Dual Boot'] = df_resumo
        
        arquivo_excel = salvar_multiplas_abas(
            dados_abas,
            f"dual_boot_analise_{timestamp}",
            "relatorios_gerados/dual_boot"
        )
        
        # Monta resultado
        resultado = "🔍 ANÁLISE DE DUAL BOOT (ENDEREÇOS MAC DUPLICADOS)\n"
        resultado += "=" * 55 + "\n\n"
        
        # Conta MACs com 2+ linhas vs dual boot real
        macs_multiplas_linhas = sum(1 for hosts in mac_groups.values() if len(hosts) > 1)
        
        resultado += f"📊 RESUMO:\n"
        resultado += f"   • Total de registros processados: {len(dados_processados)}\n"
        resultado += f"   • MACs únicos: {len(mac_groups)}\n"
        resultado += f"   • MACs com múltiplas linhas: {macs_multiplas_linhas}\n"
        resultado += f"   • MACs com dual boot real: {len(macs_duplicados)}\n\n"
        
        if macs_duplicados:
            resultado += f"⚠️ SISTEMAS COM DUAL BOOT DETECTADOS:\n\n"
            
            for i, item in enumerate(macs_duplicados[:10], 1):
                resultado += f"   {i}. MAC: {item['mac']}\n"
                resultado += f"      Hostnames ({item['quantidade_hosts']}): {', '.join(item['hostnames_unicos'])}\n"
                resultado += f"      Sistemas Operacionais ({item['quantidade_sos']}): {', '.join(item['sistemas_operacionais'])}\n"
                
                # Mostra detalhes dos sistemas
                for detalhe in item['detalhes']:
                    resultado += f"        • {detalhe['hostname']} - {detalhe['so']} ({detalhe['ip']})\n"
                
                resultado += "\n"
            
            if len(macs_duplicados) > 10:
                resultado += f"   ... e mais {len(macs_duplicados) - 10} sistemas dual boot\n\n"
        else:
            resultado += f"✅ NENHUM SISTEMA DUAL BOOT ENCONTRADO\n\n"
        
        # Estatísticas adicionais
        if macs_duplicados:
            total_hosts = sum(item['quantidade_hosts'] for item in macs_duplicados)
            total_sos = sum(item['quantidade_sos'] for item in macs_duplicados)
            mac_mais_complexo = max(macs_duplicados, key=lambda x: x['quantidade_hosts'])
            
            # Conta sistemas operacionais únicos
            todos_sos = set()
            for item in macs_duplicados:
                todos_sos.update(item['sistemas_operacionais'])
            
            resultado += f"📈 ESTATÍSTICAS DUAL BOOT:\n"
            resultado += f"   • Total de hostnames em dual boot: {total_hosts}\n"
            resultado += f"   • Sistemas operacionais únicos: {len(todos_sos)}\n"
            resultado += f"   • SOs encontrados: {', '.join(sorted(todos_sos))}\n"
            resultado += f"   • MAC mais complexo: {mac_mais_complexo['mac']} ({mac_mais_complexo['quantidade_hosts']} hosts)\n"
            resultado += f"   • Média de hosts por MAC: {total_hosts / len(macs_duplicados):.1f}\n\n"
        
        abas_geradas = list(dados_abas.keys())
        resultado += f"💾 ARQUIVO GERADO:\n   • {arquivo_excel}\n"
        resultado += f"     Abas: {', '.join(abas_geradas)}\n\n"
        
        resultado += f"💡 INTERPRETAÇÃO:\n"
        if macs_duplicados:
            resultado += f"   • Dual boot detectado: máquinas com múltiplos sistemas operacionais\n"
            resultado += f"   • Cada MAC representa uma máquina física\n"
            resultado += f"   • Múltiplos hostnames = diferentes SOs na mesma máquina\n\n"
        
        resultado += f"📋 Análise concluída em {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n"
        
        return resultado
        
    except Exception as e:
        return f"❌ ERRO: {str(e)}\n\nVerifique se o arquivo é um relatório de dual boot válido com as colunas: Nome do sistema, Endereço IP, Endereço MAC, Nome de SO, Último inventário."