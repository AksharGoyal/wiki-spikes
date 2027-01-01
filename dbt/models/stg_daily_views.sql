-- One row per article per day, from every daily file.
select
    cast(regexp_extract(filename, '\d{4}-\d{2}-\d{2}') as date) as day,
    title,
    views
from read_parquet('{{ var("views_path") }}', filename = true)
