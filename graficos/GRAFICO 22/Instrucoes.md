
---

### Estrutura do Processo de Geração - Gráfico 22 (Volume de Produção por Unidade)

**1. Lógica de Agrupamento e Pré-processamento (ETL):**

* **Mapeamento Regional:** O sistema cruza a **Coluna G** (Cidade) com a Tabela de Regiões.
* **Tratamento da Coluna FT (Valores):**
* **Limpeza:** Ignorar células vazias.
* **Conversão Numérica:** Substituir vírgula (`,`) por ponto (`.`) para corrigir decimais (ex: `1,1` vira `1.1`). Converter texto para *Float*.


* **Tratamento da Coluna FS (Categorias/Unidades):**
* **Não usar Split:** Diferente dos gráficos anteriores, aqui **NÃO** devemos separar "Litro, Kg".
* *Motivo:* Se uma célula diz "Litro, Kg" e o valor é "150", não sabemos quanto é litro e quanto é Kg. Devemos tratar "Litro, Kg" como uma **categoria única** composta.


* **Agregação:** Somar os valores da Coluna FT agrupados pelo texto da Coluna FS.

**2. Estrutura do Objeto (O Gráfico Gerado):**
Para cada região processada, será gerada uma imagem única com um gráfico de colunas ou barras.

* **Tipo de Gráfico:** Colunas (*Column Chart*).
* **Título/Identificação:** Nome da Região - "Volume de Produção (Agroindústria)".
* **Eixo Principal (X) - Categorias:**
* Serão as unidades encontradas na Coluna FS (ex: "Kg", "Litro", "Unidade", "Litro, Kg").


* **Eixo de Valores (Y) - Métrica:**
* **Soma Total** da produção (Coluna FT) para aquela unidade específica.


* **Rótulos de Dados:**
* Exibir o valor total acima de cada barra.



**3. Exemplo Visual da Lógica:**
Se na região tivermos os dados:

* Kg: 600
* Kg: 400
* Litro: 50
* Litro, Kg: 150

O gráfico terá 3 barras:

1. **Kg:** 1000 (Altura da barra)
2. **Litro:** 50
3. **Litro, Kg:** 150

**Resumo do Fluxo Técnico:**
Lê Região (Col G)  Lê par FS/FT  Limpa número em FT (1,1 -> 1.1)  Agrupa por texto exato de FS  Soma valores  Plota Gráfico de Colunas  Gera Imagem.