# Dados Educacionais do Brasil

Pipeline para baixar microdados oficiais do Censo Escolar e resultados do IDEB, consolidar as escolas em CSV e explorar os dados em um dashboard interativo com Streamlit e Plotly.

## Instalação

```bash
pip install -r requirements.txt
```

## Execução

Na pasta `projeto_educacao/`, execute nesta ordem:

```bash
python baixar_kaggle.py
streamlit run dashboard.py
```

`baixar_kaggle.py` obtém publicamente o arquivo `semantic__obt_inep_ideb_escola_ano.parquet` do dataset [BR IDEB (INEP): Analytics](https://www.kaggle.com/datasets/lucasrangelss/ideb-analytics), salva o Parquet em `dados_educacao_brasil/ideb/` e gera `ideb_escolas_brasil_completo.csv` (dados completos em formato longo) e `escolas_brasil_ideb_completo.csv` (uma linha por escola, pronto para o dashboard). O script informa quantas das 27 UFs estão presentes.

O download alternativo dos microdados oficiais pode ser tentado separadamente com `python baixar_dados.py`; se algum arquivo for obtido, execute `python processar_dados.py` para processá-lo. Esses dois scripts não são necessários para usar o Parquet do Kaggle.

O pipeline tenta o Censo Escolar 2025 e usa 2024 ou 2023 como fallback. Os arquivos são extraídos em `dados_educacao_brasil/censo/` e `dados_educacao_brasil/ideb/`. O resultado consolidado é `escolas_brasil_ideb_completo.csv`.

O dashboard oferece filtros por UF, município, nota e etapa/ano do IDEB, abas de ranking, comparação estadual, distribuição, mapa por UF, tabela para download e exploração combinada com gráficos de barras, pizza e linhas.

**Aviso:** o IDEB não existe para todas as escolas. Escolas rurais, pequenas ou sem resultados divulgados podem aparecer com valores ausentes (`NaN`). Os downloads dependem da disponibilidade dos links do INEP; falhas são registradas e não interrompem as demais tentativas.