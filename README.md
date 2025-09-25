# Gerador de Matriz de Custos

Este é um aplicativo web construído com Streamlit para processar planilhas de notas fiscais e gerar uma tabela consolidada para análise de custos e criação de um cronograma de desembolso.

## 📜 Descrição

O aplicativo automatiza o processo de limpeza, transformação, agregação e cálculo de totais a partir de uma planilha de entrada. Ele foi projetado para lidar com dados financeiros de projetos, categorizando custos e gerando totais mensais por aplicação, facilitando a visualização e o controle financeiro.

## ✨ Funcionalidades

- **Upload de Arquivos:** Interface simples para carregar planilhas no formato `.xlsx`.
- **Validação de Dados:** Verifica se a planilha de entrada contém as colunas necessárias para o processamento.
- **Processamento Automatizado:** Executa uma série de etapas de tratamento de dados:
    - Limpeza de dados (remoção de espaços, conversão de tipos).
    - Agregação de valores por aplicação, classificação e data.
    - Geração de novas categorias de custo (Custos Diretos, Indiretos, etc.).
    - Cálculo de subtotais e totais gerais.
- **Exportação de Resultados:** Permite o download da tabela processada em um novo arquivo `.xlsx`.
- **Visualização Prévia:** Exibe o resultado final na tela antes do download.

## 🚀 Como Executar o Projeto Localmente

Siga os passos abaixo para rodar o aplicativo em sua máquina.

### Pré-requisitos

- Python 3.8 ou superior
- Pip (gerenciador de pacotes do Python)

### 1. Clone o Repositório (Opcional)

Se você tiver o projeto em uma pasta, pule para o próximo passo.
```bash
git clone <url-do-seu-repositorio>
cd <nome-da-pasta-do-projeto>
```

### 2. Crie um Ambiente Virtual (Recomendado)

É uma boa prática isolar as dependências do projeto.
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Instale as Dependências

O arquivo `requirements.txt` contém todas as bibliotecas necessárias.
```bash
pip install -r requirements.txt
```

### 4. Execute o Aplicativo

Use o comando do Streamlit para iniciar o servidor local.
```bash
streamlit run gera_matriz_revisado.py
```

Após executar o comando, o aplicativo abrirá automaticamente no seu navegador web.

## 📁 Estrutura do Projeto

- **`gera_matriz_revisado.py`**: O script principal do Python que contém toda a lógica de processamento de dados e a interface do Streamlit.
- **`requirements.txt`**: Arquivo que lista as dependências do Python para o projeto.
- **`README.md`**: Este arquivo de documentação.

## 📋 Formato do Arquivo de Entrada

Para que o aplicativo funcione corretamente, a planilha enviada (`.xlsx`) deve conter, no mínimo, as seguintes colunas com estes nomes exatos:

- `Aplicação (local aeroporto)`
- `Classificação`
- `Data de compensação`
- `Valor`
