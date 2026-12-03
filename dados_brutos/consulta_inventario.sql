-- Inventário de metadados das tabelas de um dataset do data lake.
--
-- Roda uma vez por dataset no BigQuery e exporta o resultado como CSV para
-- esta mesma pasta, com os nomes que o README indica:
--
--     educacao_inep_dados_abertos  ->  inventario_inep.csv
--     educacao_fnde_dados_abertos  ->  inventario_fnde.csv
--     gold_acesso_ensino_superior  ->  inventario_gold.csv
--
-- Substitua <projeto> e <dataset> antes de executar.
--
-- As quatro colunas do SELECT são exatamente as que o parse_metadados.py
-- espera encontrar, nesta ordem e com estes nomes.
--
-- Sobre a coluna description: no BigQuery a descrição da tabela não é uma
-- coluna de INFORMATION_SCHEMA.TABLES, e sim uma OPÇÃO da tabela, guardada
-- em TABLE_OPTIONS sob option_name = 'description'. O valor vem devolvido
-- já entre aspas, por ser o literal da opção — é por isso que o parser
-- começa removendo as aspas externas.
--
-- Sobre a data de modificação: ela vem de __TABLES__, que é por dataset.
-- A view INFORMATION_SCHEMA.TABLE_STORAGE também traz essa informação, mas
-- exige qualificador de região e tem escopo de projeto inteiro, não de
-- dataset — ver a alternativa comentada no fim deste arquivo.

SELECT
  t.table_schema,
  t.table_name,
  o.option_value                            AS description,
  TIMESTAMP_MILLIS(s.last_modified_time)    AS ultima_modificacao

FROM `<projeto>.<dataset>.INFORMATION_SCHEMA.TABLES` AS t

-- A descrição é opcional: LEFT JOIN para que tabela sem descrição ainda
-- apareça no inventário. Ela conta para o total e para a medição de
-- completude, então não pode ser perdida aqui.
LEFT JOIN `<projeto>.<dataset>.INFORMATION_SCHEMA.TABLE_OPTIONS` AS o
  ON  o.table_schema = t.table_schema
  AND o.table_name   = t.table_name
  AND o.option_name  = 'description'

-- __TABLES__ guarda last_modified_time em milissegundos desde a época;
-- TIMESTAMP_MILLIS converte para o formato que o parser espera.
LEFT JOIN `<projeto>.<dataset>.__TABLES__` AS s
  ON s.table_id = t.table_name

-- Só tabelas de fato: exclui views e views materializadas, que não são
-- unidades publicadas no catálogo com metadados próprios.
WHERE t.table_type = 'BASE TABLE'

ORDER BY t.table_name;


-- ---------------------------------------------------------------------------
-- ALTERNATIVA, com INFORMATION_SCHEMA.TABLE_STORAGE
-- ---------------------------------------------------------------------------
-- Equivalente, caso se prefira não usar __TABLES__. Exige saber a região do
-- dataset (region-us, region-southamerica-east1 etc.) e filtrar pelo dataset,
-- porque a view cobre o projeto inteiro. A coluna já é TIMESTAMP, então não
-- precisa de conversão.
--
-- SELECT
--   t.table_schema,
--   t.table_name,
--   o.option_value                AS description,
--   s.storage_last_modified_time  AS ultima_modificacao
-- FROM `<projeto>.<dataset>.INFORMATION_SCHEMA.TABLES` AS t
-- LEFT JOIN `<projeto>.<dataset>.INFORMATION_SCHEMA.TABLE_OPTIONS` AS o
--   ON  o.table_schema = t.table_schema
--   AND o.table_name   = t.table_name
--   AND o.option_name  = 'description'
-- LEFT JOIN `<projeto>.region-<REGIAO>.INFORMATION_SCHEMA.TABLE_STORAGE` AS s
--   ON  s.table_schema = t.table_schema
--   AND s.table_name   = t.table_name
-- WHERE t.table_type = 'BASE TABLE'
-- ORDER BY t.table_name;
