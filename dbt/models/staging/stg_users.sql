-- Staging model for user dimension
-- This model creates a clean user dimension from the engagement data

with user_data as (
    select distinct
        user_id,
        location,
        language,
        user_past_sentiment_avg,
        user_engagement_growth,
        buzz_change_rate,
        min(timestamp) as first_post_date,
        max(timestamp) as last_post_date,
        count(*) as total_posts,
        avg(sentiment_score) as avg_sentiment_score,
        avg(engagement_rate) as avg_engagement_rate,
        sum(likes_count) as total_likes,
        sum(shares_count) as total_shares,
        sum(comments_count) as total_comments,
        sum(impressions) as total_impressions,
        count(distinct platform) as platforms_used,
        count(distinct brand_name) as brands_interacted_with,
        count(distinct topic_category) as topics_covered
    from {{ ref('stg_social_media_engagement') }}
    group by 
        user_id, 
        location, 
        language, 
        user_past_sentiment_avg, 
        user_engagement_growth, 
        buzz_change_rate
),

final as (
    select
        user_id,
        location,
        language,
        user_past_sentiment_avg,
        user_engagement_growth,
        buzz_change_rate,
        first_post_date,
        last_post_date,
        total_posts,
        avg_sentiment_score,
        avg_engagement_rate,
        total_likes,
        total_shares,
        total_comments,
        total_impressions,
        platforms_used,
        brands_interacted_with,
        topics_covered,
        
        -- Calculate user activity metrics
        (last_post_date - first_post_date) as user_activity_span_days,
        case 
            when (last_post_date - first_post_date) > 0 
            then total_posts::float / (last_post_date - first_post_date)
            else 0
        end as posts_per_day,
        
        -- User engagement tier
        case 
            when avg_engagement_rate >= 0.1 then 'High Engager'
            when avg_engagement_rate >= 0.05 then 'Medium Engager'
            else 'Low Engager'
        end as engagement_tier,
        
        -- User sentiment profile
        case 
            when avg_sentiment_score >= 0.3 then 'Positive User'
            when avg_sentiment_score <= -0.3 then 'Negative User'
            else 'Neutral User'
        end as sentiment_profile,
        
        -- User activity level
        case 
            when total_posts >= 50 then 'Very Active'
            when total_posts >= 20 then 'Active'
            when total_posts >= 10 then 'Moderate'
            else 'Low Activity'
        end as activity_level
        
    from user_data
)

select * from final
