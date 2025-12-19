

### Estrutura do Processo de Geração - Gráfico 25 (Exploração Madeireira)

**1. Lógica de Agrupamento e Pré-processamento (ETL):**

* **Mapeamento:** O sistema consulta a **Planilha de Regiões** e cruza com a **Coluna G** (Cidade).
* **Tratamento de Dados (Coluna FY):**
* O sistema deve ler os valores de texto da coluna.
* **Normalização:** Padronizar respostas (ex: "sim" = "Sim", "não" = "Não").
* **Vazios:** Definir se células vazias contam como "Não respondeu" ou se são ignoradas. (Geralmente, em perguntas de "Sim/Não", vazios são tratados como "Não informou").


* **Iteração:** Gera uma imagem única para cada região identificada.

**2. Estrutura do Objeto (O Gráfico Gerado):**
Para cada região processada, será gerada uma imagem contendo um gráfico de distribuição:

* **Tipo de Gráfico:** Pizza (*Pie Chart*).
* **Título/Identificação:** Nome da Região - "Exploração de Mata Nativa (Produtos Madeireiros)".
* **Fonte de Dados:** **Coluna FY**.
* **Categorias (Fatias):**
* As respostas encontradas (Geralmente "Sim" e "Não").


* **Métrica:** Percentual (%) de produtores que exploram madeira na mata nativa versus os que não exploram.

**Resumo do Fluxo Técnico:**
Lê Coluna G (Região)  Lê Coluna FY  Agrupa por Resposta (Sim/Não)  Conta Frequência  Monta Gráfico de Pizza  Gera Imagem Final da Região.