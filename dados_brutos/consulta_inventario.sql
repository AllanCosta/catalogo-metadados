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

SELECT
  t.table_schema,
  t.table_name,
  o.option_value                    AS description,
  s.storage_last_modified_time      AS ultima_modificacao

FROM `<projeto>.<dataset>.INFORMATION_SCHEMA.TABLES` AS t

-- A descrição é opcional: LEFT JOIN para que tabela sem descrição ainda
-- apareça no inventário. Ela conta para o total e para a medição de
-- completude, então não pode ser perdida aqui.
LEFT JOIN `<projeto>.<dataset>.INFORMATION_SCHEMA.TABLE_OPTIONS` AS o
  ON  o.table_schema = t.table_schema
  AND o.table_name   = t.table_name
  AND o.option_name  = 'description'

-- Data da última modificação observada no armazenamento. Também opcional.
LEFT JOIN `<projeto>.<dataset>.INFORMATION_SCHEMA.TABLE_STORAGE` AS s
  ON  s.table_schema = t.table_schema
  AND s.table_name   = t.table_name

-- Só tabelas de fato: exclui views e views materializadas, que não são
-- unidades publicadas no catálogo com metadados próprios.
WHERE t.table_type = 'BASE TABLE'

ORDER BY t.table_name
