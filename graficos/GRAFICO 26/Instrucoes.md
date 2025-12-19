

### Estrutura do Processo de Geração - Gráfico 26 (Renda Familiar: Lote vs. Externa)

**1. Lógica de Agrupamento e Pré-processamento (ETL de Contagem):**

* **Mapeamento:** O sistema consulta a **Planilha de Regiões** e cruza com a **Coluna G** (Cidade).
* **Limpeza de Dados (GQ, GR):**
* **Vazios:** Ignorar células em branco.
* **Conversão Numérica:** Substituir vírgula por ponto (ex: `1500,00` vira `1500.00`) e converter para **Float**.
* **Tratamento do Zero:** O valor `0` deve ser mantido, pois indica famílias sem renda naquela categoria.


* **Agrupamento e Ordenação:**
* Agrupar por **Valores Únicos** encontrados na região (separadamente para cada coluna).
* Contar a **Frequência** (quantas famílias declararam exatamente aquele valor).
* **Ordenar** os valores de forma crescente (menor para o maior) para criar o efeito de "escada".



**2. Estrutura do Objeto (Layout da Imagem):**
A imagem será composta por **2 Gráficos de Barras Verticais** dispostos lado a lado (1 linha x 2 colunas).

* **Título Geral:** Nome da Região - "Escala de Renda Familiar (Mensal)".

#### **Painel A (Esquerda): Renda do Lote (Produção)**

* **Fonte de Dados:** **Coluna GQ**.
* **Tipo de Gráfico:** Barras Verticais (*Bar Chart*).
* **Eixo Y (Altura):** Valor monetário (R$).
* **Eixo X:** Índice dos valores ordenados.
* **Anotações:**
* **Topo da Barra:** Valor formatado (ex: "R$ 0", "R$ 1.500").
* **Base da Barra:** Frequência de ocorrência (ex: "8x" - indica que 8 famílias ganham esse valor).



#### **Painel B (Direita): Renda Fora do Lote (Externa)**

* **Fonte de Dados:** **Coluna GR**.
* **Tipo de Gráfico:** Barras Verticais (*Bar Chart*).
* **Eixo Y (Altura):** Valor monetário (R$).
* **Eixo X:** Índice dos valores ordenados.
* **Anotações:**
* **Topo da Barra:** Valor formatado (ex: "R$ 1.212").
* **Base da Barra:** Frequência de ocorrência (ex: "15x" - comum para valores de salário mínimo ou aposentadoria).



**3. Detalhes Visuais:**

* **Eixo Y:** Visível para referência de escala de dinheiro.
* **Eixo X:** Sem marcas de graduação numéricas, apenas a linha do eixo.
* **Layout:** GridSpec(1, 2) - Dois painéis alinhados horizontalmente.
* **Cores:** Sugere-se usar uma cor diferente para cada painel (ex: Verde para Lote, Azul para Externa) para diferenciar visualmente as fontes de renda.

---

**Resumo do Fluxo Técnico:**

1. Lê Região (Col G).
2. **Painel GQ (Lote):** Limpa -> Agrupa Únicos -> Conta Freq -> Ordena Crescente -> Plota Barra (R$).
3. **Painel GR (Externa):** Limpa -> Agrupa Únicos -> Conta Freq -> Ordena Crescente -> Plota Barra (R$).
4. Gera Imagem Consolidada da Região.