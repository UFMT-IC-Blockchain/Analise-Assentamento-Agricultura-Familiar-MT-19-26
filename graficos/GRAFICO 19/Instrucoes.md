
---

### Estrutura do Processo de Geração - Gráfico 19 (Extrativismo: Faixas de Produção e Renda) - *Revisado*

**1. Lógica de Agrupamento e Pré-processamento (ETL Rigoroso):**

* **Mapeamento:** Cruza a **Coluna G** (Cidade) com a Tabela de Regiões.
* **Tratamento das Colunas FL e FM (Quantidades):**
* Como os dados são faixas (ex: "2 a 4", "50 a 200", "Mais de 50"), o sistema **NÃO** deve tentar somar.
* Deve tratar cada faixa como uma **Categoria de Texto**.
* O sistema contará a **frequência** (quantas vezes cada faixa aparece).


* **Tratamento da Coluna FN (Valor R$):**
* **Limpeza:** O sistema deve ignorar textos como "Não soube informar" ou células vazias.
* **Conversão:** Deve converter strings numéricas para *float* (substituindo vírgula por ponto, ex: "1,5" vira `1.5`; "1500" vira `1500.0`).
* **Agregação:** Após a limpeza, realiza a **SOMA** total dos valores monetários para a região.



**2. Estrutura do Objeto (Layout da Imagem):**
A imagem será dividida em um layout de **3 Painéis** para acomodar as diferenças de dados (Consumo, Venda e Dinheiro).

* **Título Geral da Imagem:** Nome da Região - "Extrativismo: Volumes e Renda".

#### **Painel A (Superior Esquerdo): Consumo na Propriedade**

* **Pergunta:** Qual a quantidade consumida... (kg/mês)?
* **Fonte de Dados:** **Coluna FL**.
* **Tipo de Gráfico:** Pizza (*Pie Chart*).
* **Dados:** Frequência das faixas (ex: % de pessoas que consomem "2 a 4 kg", % que consomem "10 a 20 kg").
* **Legenda:** As faixas de peso.

#### **Painel B (Inferior Esquerdo): Comercialização**

* **Pergunta:** Qual a quantidade comercializada... (kg/mês)?
* **Fonte de Dados:** **Coluna FM**.
* **Tipo de Gráfico:** Pizza (*Pie Chart*).
* **Dados:** Frequência das faixas de venda (ex: "50 a 200", "Mais de 500").
* **Nota:** Permite visualizar se a produção é de pequena ou grande escala.

#### **Painel C (Direita - Ocupando toda a altura): Renda Mensal (R$)**

* **Pergunta:** Qual é o valor mensal comercializado?
* **Fonte de Dados:** **Coluna FN** (Tratada/Limpa).
* **Tipo de Gráfico:** Coluna Simples (*Column Chart*) ou Indicador de Cartão (Card).
* **Visual:** Uma barra robusta representando o **Valor Total (Soma)** movimentado na região.
* **Rótulo:** Deve exibir o valor formatado em moeda (ex: **R$ 15.400,00**).
* **Subtítulo do Painel:** "Valor Total Movimentado na Região (Estimado)".

---

**Resumo do Fluxo Técnico:**

1. Lê dados da Região.
2. **Painel A:** Agrupa **Col FL** por texto (faixas)  Conta  Plota Pizza.
3. **Painel B:** Agrupa **Col FM** por texto (faixas)  Conta  Plota Pizza.
4. **Painel C:** Limpa **Col FN** (Regex para extrair números, replace ',' por '.')  Soma Total  Plota Barra de Valor.
5. Gera Imagem Consolidada.