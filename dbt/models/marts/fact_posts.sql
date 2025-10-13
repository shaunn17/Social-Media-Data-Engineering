-- Fact table for social media posts
-- This model creates the main fact table with all engagement metrics

with engagement_data as (
    select
        -- Primary keys
        post_id,
        user_id,
        
        -- Time dimensions
        timestamp,
        post_date,
        post_hour,
        day_of_week_num,
        day_of_week,
        
        -- Platform and content dimensions
        platform,
        location,
        language,
        topic_category,
        
        -- Content metrics
        hashtag_count,
        mention_count,
        
        -- Sentiment metrics
        sentiment_score,
        sentiment_label,
        sentiment_category,
        emotion_type,
        toxicity_score,
        
        -- Engagement metrics
        likes_count,
        shares_count,
        comments_count,
        impressions,
        engagement_rate,
        engagement_rate_calculated,
        engagement_level,
        total_engagement,
        
        -- Brand and campaign dimensions
        brand_name,
        product_name,
        campaign_name,
        campaign_phase,
        
        -- User metrics
        user_past_sentiment_avg,
        user_engagement_growth,
        buzz_change_rate,
        
        -- Metadata
        created_at,
        updated_at
        
    from {{ ref('stg_social_media_engagement') }}
),

final as (
    select
        *,
        
        -- Calculate additional derived metrics
        case 
            when impressions > 0 then (likes_count::float / impressions) * 100
            else 0
        end as like_rate_percent,
        
        case 
            when impressions > 0 then (shares_count::float / impressions) * 100
            else 0
        end as share_rate_percent,
        
        case 
            when impressions > 0 then (comments_count::float / impressions) * 100
            else 0
        end as comment_rate_percent,
        
        -- Content complexity score
        (hashtag_count * 0.3 + mention_count * 0.2 + length(text_content) / 100 * 0.5) as content_complexity_score,
        
        -- Engagement quality score
        case 
            when engagement_rate >= 0.1 and sentiment_score >= 0.3 then 'High Quality'
            when engagement_rate >= 0.05 and sentiment_score >= 0 then 'Medium Quality'
            else 'Low Quality'
        end as engagement_quality,
        
        -- Time-based engagement patterns
        case 
            when post_hour between 9 and 17 then 'Business Hours'
            when post_hour between 18 and 22 then 'Evening'
            when post_hour between 23 and 5 then 'Late Night'
            else 'Early Morning'
        end as posting_time_category
        
    from engagement_data
)

select * from final
