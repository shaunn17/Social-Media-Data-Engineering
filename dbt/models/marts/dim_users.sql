-- User dimension table
-- This model creates a comprehensive user dimension

with user_data as (
    select * from {{ ref('stg_users') }}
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
        user_activity_span_days,
        posts_per_day,
        engagement_tier,
        sentiment_profile,
        activity_level,
        
        -- Additional user metrics
        case 
            when total_impressions > 0 then (total_likes + total_shares + total_comments)::float / total_impressions
            else 0
        end as overall_engagement_rate,
        
        -- User value score (combination of activity and engagement)
        (total_posts * 0.3 + avg_engagement_rate * 100 * 0.4 + platforms_used * 0.1 + brands_interacted_with * 0.2) as user_value_score,
        
        -- User retention indicator
        case 
            when last_post_date >= current_date - interval '7 days' then 'Active'
            when last_post_date >= current_date - interval '30 days' then 'Recently Active'
            else 'Inactive'
        end as retention_status,
        
        -- Geographic region (simplified)
        case 
            when location like '%USA%' or location like '%United States%' then 'North America'
            when location like '%Canada%' then 'North America'
            when location like '%Mexico%' then 'North America'
            when location like '%Brazil%' or location like '%Argentina%' or location like '%Chile%' then 'South America'
            when location like '%UK%' or location like '%United Kingdom%' or location like '%London%' then 'Europe'
            when location like '%Germany%' or location like '%France%' or location like '%Spain%' or location like '%Italy%' then 'Europe'
            when location like '%China%' or location like '%Japan%' or location like '%South Korea%' then 'Asia'
            when location like '%India%' or location like '%Singapore%' then 'Asia'
            when location like '%Australia%' or location like '%New Zealand%' then 'Oceania'
            else 'Other'
        end as geographic_region,
        
        -- User lifecycle stage
        case 
            when user_activity_span_days <= 7 then 'New User'
            when user_activity_span_days <= 30 then 'Growing User'
            when user_activity_span_days <= 90 then 'Established User'
            else 'Veteran User'
        end as lifecycle_stage
        
    from user_data
)

select * from final
