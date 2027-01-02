-- The 10 biggest spikes of each day by ratio and by extra views, ready for the chart.
-- An article in both top 10s has one row, with both ranks.
with articles as (
    select *
    from {{ ref('fct_article_spikes') }}
    -- Pages such as "Special:Search" are not articles, but "Dune:_Part_Two" is
    where not regexp_matches(
        title,
        '^(Category|Draft|File|Help|MediaWiki|Module|Portal|Special|Talk|Template|User|Wikipedia)(_talk)?:'
    )
    and views >= 10000
    and title not in (select title from {{ ref('excluded_titles') }})
)

select
    day,
    row_number() over (partition by day order by ratio desc, views desc) as rank,
    row_number() over (partition by day order by extra_views desc, views desc) as extra_rank,
    title,
    views,
    baseline,
    ratio,
    extra_views
from articles
qualify rank <= 10 or extra_rank <= 10
order by day, rank
