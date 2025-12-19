
---

### Estrutura do Processo de Geração - Gráfico 21 (Registros Sanitários)

**1. Lógica de Agrupamento e Pré-processamento (ETL Robusto):**

* **Mapeamento:** O sistema consulta a **Planilha de Regiões** e cruza com a **Coluna G** (Cidade).
* **Normalização de Negativos (Coluna FQ):**
* O sistema deve identificar todas as variações de resposta negativa: células **vazias**, células com texto **"none"** ou **"Não"**.
* Todas essas variações devem ser convertidas para uma categoria única: **"Não possui"**.


* **Tratamento de Multi-valorados (Split):**
* Para células com conteúdo (ex: *"SIM - Sistema de Inspeção Municipal, SIE – Serviço de Inspeção Estadual"*), o sistema deve aplicar a função **Split** na vírgula.
* Deve contabilizar cada registro individualmente (neste exemplo, +1 para SIM e +1 para SIE).


* **Output:** Gera uma imagem única para cada região identificada.

**2. Estrutura do Objeto (O Gráfico Gerado):**
Para cada região processada, será gerada uma imagem contendo um gráfico de distribuição:

* **Tipo de Gráfico:** Pizza (*Pie Chart*).
* **Título/Identificação:** Nome da Região - "Registros Sanitários".
* **Fonte de Dados:** **Coluna FQ** (Processada).
* **Categorias (Fatias):**
* **Não possui:** (Agrupamento de vazios e "none").
* **VISA:** Vigilância Sanitária.
* **SIM:** Sistema de Inspeção Municipal.
* **SIE:** Serviço de Inspeção Estadual.
* **SIF:** (Caso apareça).
* **Outros:** (Categoria "other").


* **Métrica:** Percentual de frequência de cada tipo de registro na região.

**3. Observação Visual:**

* Como a quantidade de "vazios/none" parece ser grande na amostra, o gráfico provavelmente terá uma fatia dominante indicando a falta de registros, e fatias menores detalhando os registros existentes.

**Resumo do Fluxo:**
Lê Coluna G  Lê Coluna FQ  Normaliza ("none"/vazio = "Não possui")  Aplica Split nos demais  Conta Frequências  Monta Pizza  Gera Imagem Final da Região.