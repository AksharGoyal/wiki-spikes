-- Each article's views on a day, compared with its normal level.
-- Only days with all 28 earlier days loaded are included.
with complete_days as (
    select day
    from (select distinct day from {{ ref('stg_daily_views') }})
    qualify count(*) over (
        order by day
        range between interval 28 days preceding and interval 1 day preceding
    ) = 28
),

history as (
    select
        day,
        title,
        views,
        list(views) over (
            partition by title
            order by day
            range between interval 28 days preceding and interval 1 day preceding
        ) as previous_views
    from {{ ref('stg_daily_views') }}
),

baselines as (
    select
        day,
        title,
        views,
        -- A missing day had under 100 views, so count it as 100
        list_median(list_resize(coalesce(previous_views, []), 28, 100)) as baseline
    from history
    where day in (select day from complete_days)
)

select
    day,
    title,
    views,
    baseline,
    views / baseline as ratio
from baselines
