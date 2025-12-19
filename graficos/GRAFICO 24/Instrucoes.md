
---

### Estrutura do Processo de Geração - Gráfico 24 (Escala de Valores e Frequência)

**1. Lógica de Agrupamento e Pré-processamento (ETL de Contagem):**

* **Mapeamento:** O sistema consulta a **Planilha de Regiões** e cruza com a **Coluna G** (Cidade).
* **Limpeza de Dados (FU, FV, FW):**
    * **Vazios:** Ignorar células em branco.
    * **Conversão Numérica:** Substituir vírgula por ponto (ex: `3,3` vira `3.3`) e converter para **Float** para garantir ordenação numérica correta.
* **Agrupamento e Ordenação:**
    * Agrupar por **Valores Únicos** encontrados na região.
    * Contar a **Frequência** (quantas vezes cada valor aparece).
    * **Ordenar** os valores de forma crescente (menor para o maior) para criar o efeito de "escada".

**2. Estrutura do Objeto (Layout da Imagem):**
A imagem será composta por **3 Gráficos de Barras Verticais** dispostos lado a lado (1 linha x 3 colunas).

* **Título Geral:** Nome da Região - "Escala de Produção e Faturamento (Agroindústria)".

#### **Painel A (Esquerda): Consumo Mensal (Qtd Exata)**
* **Fonte de Dados:** **Coluna FU**.
* **Tipo de Gráfico:** Barras Verticais (*Bar Chart*).
* **Eixo Y (Altura):** Magnitude do valor consumido.
* **Eixo X:** Índice dos valores ordenados.
* **Anotações:**
    * **Topo da Barra:** Valor exato (ex: "10").
    * **Base da Barra:** Frequência de ocorrência (ex: "5x").

#### **Painel B (Centro): Venda Mensal (Qtd Exata)**
* **Fonte de Dados:** **Coluna FV**.
* **Tipo de Gráfico:** Barras Verticais (*Bar Chart*).
* **Eixo Y (Altura):** Magnitude do valor vendido.
* **Eixo X:** Índice dos valores ordenados.
* **Anotações:**
    * **Topo da Barra:** Valor exato (ex: "600").
    * **Base da Barra:** Frequência de ocorrência (ex: "2x").

#### **Painel C (Direita): Valor Comercializado (R$ Exato)**
* **Fonte de Dados:** **Coluna FW**.
* **Tipo de Gráfico:** Barras Verticais (*Bar Chart*).
* **Eixo Y (Altura):** Valor monetário (R$).
* **Eixo X:** Índice dos valores ordenados.
* **Anotações:**
    * **Topo da Barra:** Valor formatado como moeda (ex: "R$ 1.200,00").
    * **Base da Barra:** Frequência de ocorrência (ex: "3x").

**3. Detalhes Visuais:**
* **Eixo Y:** Visível para referência de escala.
* **Eixo X:** Sem marcas de graduação, apenas a linha do eixo e o rótulo "Índice dos Valores".
* **Layout:** GridSpec(1, 3) - Três painéis alinhados horizontalmente.

---

**Resumo do Fluxo Técnico:**

1. Lê Região (Col G).
2. **Painel FU:** Limpa -> Agrupa Únicos -> Conta Freq -> Ordena Crescente -> Plota Barra.
3. **Painel FV:** Limpa -> Agrupa Únicos -> Conta Freq -> Ordena Crescente -> Plota Barra.
4. **Painel FW:** Limpa -> Agrupa Únicos -> Conta Freq -> Ordena Crescente -> Plota Barra (Formatando R$).
5. Gera Imagem Consolidada da Região.
