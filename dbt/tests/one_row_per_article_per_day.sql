-- Fails if any article appears twice on the same day.
select day, title
from {{ ref('stg_daily_views') }}
group by day, title
having count(*) > 1
