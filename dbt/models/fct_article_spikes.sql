-- Each article's views on a day, compared with its normal level.
-- Only days with all the earlier days loaded are included.
with complete_days as (
    select day
    from (select distinct day from {{ ref('stg_daily_views') }})
    qualify count(*) over (
        order by day
        range between interval {{ var('baseline_days') }} days preceding and interval 1 day preceding
    ) = {{ var('baseline_days') }}
),

history as (
    select
        day,
        title,
        views,
        list(views) over (
            partition by title
            order by day
            range between interval {{ var('baseline_days') }} days preceding and interval 1 day preceding
        ) as previous_views
    from {{ ref('stg_daily_views') }}
),

baselines as (
    select
        day,
        title,
        views,
        -- A missing day had under 100 views, so count it as 100
        list_median(
            list_resize(coalesce(previous_views, []), {{ var('baseline_days') }}, 100)
        ) as baseline
    from history
    where day in (select day from complete_days)
)

select
    day,
    title,
    views,
    baseline,
    views / baseline as ratio,
    views - baseline as extra_views
from baselines
