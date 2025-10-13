-- Staging model for hashtag dimension
-- This model extracts and analyzes hashtag usage

with hashtag_data as (
    select
        post_id,
        hashtags,
        timestamp,
        platform,
        brand_name,
        topic_category,
        sentiment_score,
        engagement_rate,
        likes_count,
        shares_count,
        comments_count
    from {{ ref('stg_social_media_engagement') }}
    where hashtags is not null and hashtags != ''
),

hashtag_exploded as (
    select
        post_id,
        trim(unnest(string_to_array(hashtags, ','))) as hashtag,
        timestamp,
        platform,
        brand_name,
        topic_category,
        sentiment_score,
        engagement_rate,
        likes_count,
        shares_count,
        comments_count
    from hashtag_data
),

hashtag_stats as (
    select
        hashtag,
        count(*) as usage_count,
        count(distinct post_id) as unique_posts,
        count(distinct user_id) as unique_users,
        count(distinct platform) as platforms_used,
        count(distinct brand_name) as brands_associated,
        avg(sentiment_score) as avg_sentiment_score,
        avg(engagement_rate) as avg_engagement_rate,
        sum(likes_count) as total_likes,
        sum(shares_count) as total_shares,
        sum(comments_count) as total_comments,
        min(timestamp) as first_used,
        max(timestamp) as last_used,
        mode() within group (order by topic_category) as most_common_topic,
        mode() within group (order by platform) as most_common_platform
    from hashtag_exploded
    group by hashtag
),

final as (
    select
        hashtag,
        usage_count,
        unique_posts,
        unique_users,
        platforms_used,
        brands_associated,
        avg_sentiment_score,
        avg_engagement_rate,
        total_likes,
        total_shares,
        total_comments,
        first_used,
        last_used,
        most_common_topic,
        most_common_platform,
        
        -- Calculate hashtag popularity metrics
        case 
            when usage_count >= 100 then 'Viral'
            when usage_count >= 50 then 'Popular'
            when usage_count >= 20 then 'Trending'
            when usage_count >= 10 then 'Moderate'
            else 'Niche'
        end as popularity_tier,
        
        -- Calculate hashtag engagement tier
        case 
            when avg_engagement_rate >= 0.1 then 'High Engagement'
            when avg_engagement_rate >= 0.05 then 'Medium Engagement'
            else 'Low Engagement'
        end as engagement_tier,
        
        -- Calculate hashtag sentiment profile
        case 
            when avg_sentiment_score >= 0.3 then 'Positive'
            when avg_sentiment_score <= -0.3 then 'Negative'
            else 'Neutral'
        end as sentiment_profile,
        
        -- Calculate hashtag trendiness
        case 
            when (last_used - first_used) <= interval '7 days' and usage_count >= 20 then 'Trending'
            when (last_used - first_used) <= interval '30 days' and usage_count >= 10 then 'Recent'
            else 'Established'
        end as trend_status
        
    from hashtag_stats
    where hashtag != '' and hashtag is not null
)

select * from final
