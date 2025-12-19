
---

### Estrutura do Processo de Geração - Gráfico 23 (Canais de Comercialização)

**1. Lógica de Agrupamento e Pré-processamento (ETL):**

* **Mapeamento:** O sistema consulta a **Planilha de Regiões** e cruza com a **Coluna G** (Cidade).
* **Tratamento de Texto (Coluna FX):**
* **Multi-valorado:** É provável que as respostas contenham múltiplos canais separados por vírgula (ex: *"Venda direta ao consumidor, Feiras livres"*).
* **Ação:** O sistema deve aplicar a função **Split** (separar por vírgula) para individualizar cada canal de venda.
* **Contagem:** Se uma célula contiver 2 canais, deve contar +1 para cada um nas estatísticas da região.


* **Tratamento de Vazios:** Ignorar células em branco (pois quem não produz/vende geralmente deixa em branco).

**2. Estrutura do Objeto (O Gráfico Gerado):**
Para cada região processada, será gerada uma imagem única:

* **Tipo de Gráfico:** Pizza (*Pie Chart*).
* **Título/Identificação:** Nome da Região - "Canais de Comercialização (Agroindústria)".
* **Fonte de Dados:** **Coluna FX** (Processada/Split).
* **Categorias (Fatias):** Os canais identificados (ex: "Venda Direta", "Intermediários", "Feiras", "Cooperativas", "Supermercados").
* **Métrica:** Percentual de frequência de utilização de cada canal.

**Resumo do Fluxo Técnico:**
Lê Coluna G (Região)  Lê Coluna FX  Ignora Vazios  Aplica Split (separa por vírgula)  Agrupa Contagem por Canal  Monta Gráfico de Pizza  Gera Imagem Final da Região.