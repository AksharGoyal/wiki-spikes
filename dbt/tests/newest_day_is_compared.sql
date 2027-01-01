-- Fails if the newest day has no results, such as when an earlier day is missing.
select max(day) as newest_day
from {{ ref('stg_daily_views') }}
having max(day) not in (select day from {{ ref('fct_article_spikes') }})
