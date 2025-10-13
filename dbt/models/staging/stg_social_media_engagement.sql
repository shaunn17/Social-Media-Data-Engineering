-- Staging model for social media engagement data
-- This model cleans and standardizes the raw data

with source_data as (
    select * from {{ source('raw', 'social_media_engagement') }}
),

cleaned_data as (
    select
        -- Primary keys
        post_id,
        user_id,
        
        -- Timestamps
        timestamp,
        date(timestamp) as post_date,
        extract(hour from timestamp) as post_hour,
        extract(dow from timestamp) as day_of_week_num,
        day_of_week,
        
        -- Platform and location
        platform,
        location,
        language,
        
        -- Content
        text_content,
        hashtags,
        mentions,
        keywords,
        topic_category,
        
        -- Sentiment and emotion
        sentiment_score,
        sentiment_label,
        emotion_type,
        toxicity_score,
        
        -- Engagement metrics
        likes_count,
        shares_count,
        comments_count,
        impressions,
        engagement_rate,
        
        -- Brand and campaign info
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
        
    from source_data
),

final as (
    select
        *,
        -- Calculate derived metrics
        (likes_count + shares_count + comments_count) as total_engagement,
        case 
            when impressions > 0 then (likes_count + shares_count + comments_count)::float / impressions
            else 0
        end as engagement_rate_calculated,
        
        -- Categorize engagement levels
        case 
            when engagement_rate >= 0.1 then 'High'
            when engagement_rate >= 0.05 then 'Medium'
            else 'Low'
        end as engagement_level,
        
        -- Categorize sentiment
        case 
            when sentiment_score >= 0.5 then 'Positive'
            when sentiment_score <= -0.5 then 'Negative'
            else 'Neutral'
        end as sentiment_category,
        
        -- Extract hashtag count
        case 
            when hashtags = '' or hashtags is null then 0
            else array_length(string_to_array(hashtags, ','), 1)
        end as hashtag_count,
        
        -- Extract mention count
        case 
            when mentions = '' or mentions is null then 0
            else array_length(string_to_array(mentions, ','), 1)
        end as mention_count
        
    from cleaned_data
)

select * from final
