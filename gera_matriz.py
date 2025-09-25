import streamlit as st
import pandas as pd
import numpy as np
import re
from io import BytesIO

# =================================================================================
# CONFIGURAÇÕES E CONSTANTES
# =================================================================================

# Define as colunas que devem ser lidas da planilha original.
COLUNAS_ORIGINAIS = ['Aplicação (local aeroporto)', 'Classificação', 'Data de compensação', 'Valor']

# Define os novos nomes para as colunas após a importação.
COLUNAS_FINAIS_NOMES = ['Aplicação', 'Classificação', 'Data', 'Valor']

# Dicionário para mapear códigos de classificação para suas descrições completas.
# Usado para enriquecer os dados no final do processo.
TAREFAS_MAP = {
    '01': 'SUPRESSÃO VEGETAL / TERRAPLENAGEM', '02': 'DEMOLIÇÕES E REMOÇÕES',
    '04': 'FUNDAÇÕES',
    '05': 'ESTRUTURAS E COBERTURAS',
    '06': 'PISOS DE CONCRETO E LAJES DE TRANSIÇÃO',
    '07': 'ALVENARIAS E VEDAÇÕES',
    '08': 'IMPERMEABILIZAÇÕES',
    '09': 'REVESTIMENTOS E ACABAMENTOS',
    '10': 'PINTURAS',
    '11': 'ESQUADRIAS E SERRALHERIAS',
    '12': 'INSTALAÇÕES',
    '13': 'PAVIMENTAÇÕES',
    '14': 'URBANIZAÇÃO, CERCAMENTOS E SINALIZAÇÕES',
    '15': 'TAREFAS FINAIS DE OBRA',
    '16': 'DESPESAS INDIRETAS',
    'ADT': 'ADIANTAMENTOS',
    'ADM': 'ADMINISTRAÇÃO',
    'NFD': 'NOTAS DISTRATADAS',
    '31.01': 'ADITIVO: AMPLIAÇÃO DE ESTACIONAMENTO - INCLUINDO ADM',
    '31.02': 'ADITIVO: AUMENTO DE ESTRUTURA METÁLICA HANGARES',
    '31.03': 'ADITIVO: LOCAÇÃO DE BRITADOR - SEM ADM',
    '31.04': 'ADITIVO: DESMONTE DE MATERIAL DE 3ª CATEGORIA - SEM ADM',
    '31.05': 'ADITIVO: PÁTIO TAXIWAY - INCLUINDO TAXA ADM',
    '31.06': 'ADITIVO: AUMENTO PAVIMENTO HANGARES',
    '31.07': 'ADITIVO: EXECUÇÃO DE FAIXA DE SERVIÇO (LATERAL DO PATIO HANGARES)',
    '31.08': 'ADITIVO: GRAMA NA LATERAL DO PATIO HANGARES',
    '31.09': 'ADITIVO: INSTALAÇÃO DE TOMADAS GPU PATIO HANGARES',
    '31.10': 'ADITIVO: CLOACA',
    '31.11': 'ADITIVO: ALTERAÇÃO DE PINTURA EPOXI DE 300 PARA 500 MICRAS NOS HANGARES',
    '31.12': 'ADITIVO: ALTERAÇÃO NA PAVIMENTAção DA CONEXÃO DA TAXIWAY',
    '31.13': 'ADITIVO: PORTÕES PARA ECLUSA NA VIA DE SERVIÇO ENTRE OS HANGARES 12 E 13',
    '31.14': 'ADITIVO: REDES (ELÉTRICA, ÁGUA, E ESGOTO) NO PÁTIO TAXIWAY',
    '31.15': 'ADITIVO: AUMENTO DA ÁREA DE PAVIMENTAÇÃO (FRENTE DO ADM)',
    '31.16': 'ADITIVO: AUMENTO DA ÁREA DE MARQUISE (BLOCO 04 E ENTRE BLOCO 03/04)',
}

# Dicionário que atribui IDs numéricos a categorias especiais.
# Estes IDs são usados para forçar uma ordem de classificação específica no relatório final.
ITEM_IDS = {
    'NOTAS_DISTRATADAS': 94, 'BLANK': 95, 'ADIANTAMENTO': 96,
    'CUSTOS_DIRETO_INDIRETO': 97, 'ADMINISTRACAO': 98, 'TOTAL_SERVICOS': 99
}

# =================================================================================
# FUNÇÕES DE PROCESSAMENTO
# =================================================================================

def formatar_classificacao(classificacao: str) -> str:
    """
    Padroniza a coluna 'Classificação' para garantir consistência.
    - Converte para string e remove espaços.
    - Identifica classificações vazias como 'BLANK'.
    - Mantém códigos de aditivos (ex: '31.01') intactos.
    - Trunca códigos numéricos para os dois primeiros dígitos (ex: '01.01' vira '01').
    - Mantém códigos de texto (ex: 'ADM') como estão.
    """
    classificacao_str = str(classificacao).strip().upper()
    # Se a classificação for nula, vazia ou 'NAN', retorna o marcador 'BLANK'.
    if pd.isna(classificacao) or classificacao_str == '' or classificacao_str == 'NAN':
        return 'BLANK'
    # Se for um aditivo, retorna o código completo.
    if classificacao_str.startswith('31.'):
        return classificacao_str
    # Se começar com um dígito, pega apenas os dois primeiros caracteres.
    if re.match(r'^\d', classificacao_str):
        return classificacao_str[:2]
    # Caso contrário (ADM, ADT, etc.), retorna o próprio valor.
    return classificacao_str

def processar_dados(df: pd.DataFrame) -> pd.DataFrame:
    """Executa todo o pipeline de limpeza, transformação e agregação dos dados."""
    # 1. SELEÇÃO E LIMPEZA INICIAL
    df_selected = df[COLUNAS_ORIGINAIS].copy()
    df_selected.columns = COLUNAS_FINAIS_NOMES
    
    # Padroniza as colunas de texto para maiúsculas e remove espaços.
    for col in ['Aplicação', 'Classificação']:
        df_selected[col] = df_selected[col].astype(str).str.strip().str.upper()
    
    # Converte colunas de valor e data, descartando linhas com erros.
    df_selected['Valor'] = pd.to_numeric(df_selected['Valor'], errors='coerce')
    df_selected['Data'] = pd.to_datetime(df_selected['Data'], errors='coerce')
    df_selected.dropna(subset=['Data', 'Valor'], inplace=True)
    
    # Aplica a função de formatação para padronizar a coluna 'Classificação'.
    df_selected['Classificação'] = df_selected['Classificação'].apply(formatar_classificacao)
    
    # 2. AGREGAÇÃO
    # Agrupa os dados para somar os valores de lançamentos com a mesma Aplicação, Classificação e Data.
    df_aggregated = df_selected.groupby(['Aplicação', 'Classificação', 'Data'], as_index=False)['Valor'].sum()
    df_processed = df_aggregated.copy()

    # 3. CRIAÇÃO DA COLUNA 'Item' PARA ORDENAÇÃO
    def criar_item(classificacao):
        """Converte a 'Classificação' em um número para permitir a ordenação correta."""
        if classificacao == 'ADM': return ITEM_IDS['ADMINISTRACAO']
        if classificacao == 'ADT': return ITEM_IDS['ADIANTAMENTO']
        if classificacao == 'BLANK': return ITEM_IDS['BLANK']
        if classificacao == 'NFD': return ITEM_IDS['NOTAS_DISTRATADAS']
        if isinstance(classificacao, str) and classificacao.startswith('31.'):
            # Converte '31.XX' para o inteiro 31XX
            try: return int(classificacao.replace('.', ''))
            except (ValueError, TypeError): return 0
        # Converte classificações numéricas ('01', '02', etc.) para inteiros.
        try: return int(float(classificacao))
        except (ValueError, TypeError): return 0

    df_processed['Item'] = df_processed['Classificação'].apply(criar_item)
    
    # 4. CRIAÇÃO DA COLUNA 'Tipo Custo'
    conditions = [
        (df_processed['Item'] >= 3100) & (df_processed['Item'] < 3200),
        (df_processed['Item'] == ITEM_IDS['ADMINISTRACAO']),
        (df_processed['Item'] == ITEM_IDS['ADIANTAMENTO']),
        (df_processed['Item'] == ITEM_IDS['NOTAS_DISTRATADAS']),
        (df_processed['Item'] == 16) # Código para Custos Indiretos
    ]
    choices = [
        'ADITIVOS', 'REMUNERAÇÃO DA CONSTRUTORA - ADMINISTRAÇÃO DE OBRA',
        'ADIANTAMENTO', 'NOTAS FISCAIS DISTRATADAS', 'CUSTOS INDIRETOS DA OBRA'
    ]
    df_processed['Tipo Custo'] = np.select(conditions, choices, default='CUSTOS DIRETOS DA OBRA')
    
    # 5. CÁLCULO DAS LINHAS DE TOTAIS
    new_rows = []
    unique_combinations = df_processed[['Data', 'Aplicação']].drop_duplicates()
    for _, row in unique_combinations.iterrows():
        current_date, current_aplicacao = row['Data'], row['Aplicação']
        df_subset = df_processed[(df_processed['Data'] == current_date) & (df_processed['Aplicação'] == current_aplicacao)]
        
        # Filtra para calcular 'CUSTOS DIRETO + INDIRETO' (excluindo ADT e ADM).
        df_sub = df_subset[~df_subset['Item'].isin([ITEM_IDS['ADIANTAMENTO'], ITEM_IDS['ADMINISTRACAO']])]
        total_cost_value = df_sub['Valor'].sum()
        
        remuneration_value = df_subset[df_subset['Item'] == ITEM_IDS['ADMINISTRACAO']]['Valor'].sum()
        total_services_value = total_cost_value + remuneration_value
        
        # Adiciona as novas linhas de totais à lista.
        new_rows.append({'Aplicação': current_aplicacao, 'Classificação': 'CUSTOS DIRETO + INDIRETO', 'Data': current_date, 'Valor': total_cost_value, 'Item': ITEM_IDS['CUSTOS_DIRETO_INDIRETO'], 'Tipo Custo': 'CUSTOS DIRETO + INDIRETO'})
        new_rows.append({'Aplicação': current_aplicacao, 'Classificação': 'VALOR TOTAL DOS SERVIÇOS', 'Data': current_date, 'Valor': total_services_value, 'Item': ITEM_IDS['TOTAL_SERVICOS'], 'Tipo Custo': 'VALOR TOTAL DOS SERVIÇOS'})
    
    # 6. FINALIZAÇÃO
    df_new_rows = pd.DataFrame(new_rows)
    df_final = pd.concat([df_processed, df_new_rows], ignore_index=True)
    
    # Mapeia os códigos para suas descrições completas, mantendo os totais como estão.
    df_final['Classificação'] = df_final['Classificação'].map(TAREFAS_MAP).fillna(df_final['Classificação'])
    df_final['Aplicação'].fillna('Sem Aplicação', inplace=True)
    df_final.sort_values(by=['Data', 'Item'], ascending=[True, True], inplace=True)

    # Reverte o formato dos aditivos para 'XX,YY' para exibição no relatório final.
    aditivo_mask = df_final['Tipo Custo'] == 'ADITIVOS'
    df_final.loc[aditivo_mask, 'Item'] = df_final.loc[aditivo_mask, 'Item'].apply(lambda item: f"{str(item)[:2]},{str(item)[2:]}")
    
    # Garante que as classificações marcadas como 'BLANK' fiquem realmente vazias no Excel.
    df_final['Classificação'].replace('BLANK', '', inplace=True)

    return df_final.reset_index(drop=True)

def to_excel(df: pd.DataFrame) -> bytes:
    """Converte um DataFrame para um arquivo Excel em memória."""
    output = BytesIO()
    # Usa um ExcelWriter para salvar o DataFrame em um objeto BytesIO na memória.
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Resultado')
    # Pega o conteúdo do objeto em memória como bytes.
    processed_data = output.getvalue()
    return processed_data

# =================================================================================
# INTERFACE DO STREAMLIT
# =================================================================================

# Configurações iniciais da página do Streamlit.
st.set_page_config(page_title="Gera Matriz de Custos", page_icon="📊", layout="wide")

# Título e descrição da aplicação.
st.title("📊 Gera Tabela para Matriz de Custos")
st.write("Este aplicativo processa a tabela com as notas fiscais e gera um relatório de desembolso consolidado.")

# Componente de upload de arquivo.
notas_consolidadas = st.file_uploader("📂 Envie a planilha **notas_consolidadas.xlsx**", type=["xlsx"])

# Lógica principal que é executada após o upload do arquivo.
if notas_consolidadas is not None:
    df = pd.read_excel(notas_consolidadas)

    # Validação para garantir que a planilha contém as colunas necessárias.
    if not all(col in df.columns for col in COLUNAS_ORIGINAIS):
        st.error(f"❌ A planilha deve conter as colunas: {', '.join(COLUNAS_ORIGINAIS)}")
    else:
        st.success("✅ Planilha carregada com sucesso!")
        # Botão para iniciar o processamento.
        if st.button("🚀 Rodar Processamento"):
            # Mostra uma mensagem de "carregando" enquanto os dados são processados.
            with st.spinner('Processando dados... Isso pode levar alguns segundos.'):
                try:
                    # Chama a função principal de processamento.
                    df_final = processar_dados(df)
                    # Converte o DataFrame resultante para o formato Excel em memória.
                    excel_data = to_excel(df_final)
                    st.success("✅ Processamento concluído com sucesso!")
                    # Cria o botão de download para o arquivo gerado.
                    st.download_button(
                        label="📥 Baixar Relatório em Excel",
                        data=excel_data,
                        file_name="cronograma_desembolso.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
                except Exception as e:
                    # Exibe uma mensagem de erro caso algo falhe.
                    st.error(f"❌ Ocorreu um erro durante o processamento: {e}")

