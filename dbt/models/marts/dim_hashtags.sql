-- Hashtag dimension table
-- This model creates a comprehensive hashtag dimension

with hashtag_data as (
    select * from {{ ref('stg_hashtags') }}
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
        popularity_tier,
        engagement_tier,
        sentiment_profile,
        trend_status,
        
        -- Additional hashtag metrics
        case 
            when unique_posts > 0 then usage_count::float / unique_posts
            else 0
        end as avg_usage_per_post,
        
        case 
            when unique_users > 0 then usage_count::float / unique_users
            else 0
        end as avg_usage_per_user,
        
        -- Hashtag virality score
        (usage_count * 0.4 + avg_engagement_rate * 100 * 0.3 + platforms_used * 0.1 + brands_associated * 0.2) as virality_score,
        
        -- Hashtag category (based on common topics)
        case 
            when most_common_topic in ('Product', 'Marketing', 'Brand') then 'Brand Related'
            when most_common_topic in ('Pricing', 'Delivery', 'Support') then 'Service Related'
            when most_common_topic in ('Reviews', 'Quality') then 'Review Related'
            else 'General'
        end as hashtag_category,
        
        -- Hashtag trend direction
        case 
            when (last_used - first_used) <= interval '7 days' and usage_count >= 20 then 'Rising'
            when (last_used - first_used) <= interval '30 days' and usage_count >= 10 then 'Stable'
            when last_used < current_date - interval '30 days' then 'Declining'
            else 'Emerging'
        end as trend_direction,
        
        -- Hashtag cross-platform presence
        case 
            when platforms_used >= 4 then 'Cross-Platform'
            when platforms_used >= 2 then 'Multi-Platform'
            else 'Single-Platform'
        end as platform_presence
        
    from hashtag_data
)

select * from final
