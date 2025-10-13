-- Daily engagement metrics aggregation
-- This model provides daily aggregated metrics for BI and analytics

with daily_metrics as (
    select
        post_date,
        platform,
        brand_name,
        topic_category,
        sentiment_category,
        engagement_level,
        posting_time_category,
        
        -- Count metrics
        count(*) as total_posts,
        count(distinct user_id) as unique_users,
        count(distinct post_id) as unique_posts,
        
        -- Engagement metrics
        sum(likes_count) as total_likes,
        sum(shares_count) as total_shares,
        sum(comments_count) as total_comments,
        sum(impressions) as total_impressions,
        sum(total_engagement) as total_engagement,
        
        -- Average metrics
        avg(engagement_rate) as avg_engagement_rate,
        avg(sentiment_score) as avg_sentiment_score,
        avg(toxicity_score) as avg_toxicity_score,
        avg(hashtag_count) as avg_hashtag_count,
        avg(mention_count) as avg_mention_count,
        
        -- Content metrics
        avg(length(text_content)) as avg_content_length,
        count(case when hashtags != '' then 1 end) as posts_with_hashtags,
        count(case when mentions != '' then 1 end) as posts_with_mentions,
        
        -- Quality metrics
        count(case when engagement_level = 'High' then 1 end) as high_engagement_posts,
        count(case when sentiment_category = 'Positive' then 1 end) as positive_posts,
        count(case when sentiment_category = 'Negative' then 1 end) as negative_posts,
        count(case when sentiment_category = 'Neutral' then 1 end) as neutral_posts
        
    from {{ ref('fact_posts') }}
    group by 
        post_date, 
        platform, 
        brand_name, 
        topic_category, 
        sentiment_category, 
        engagement_level, 
        posting_time_category
),

final as (
    select
        *,
        
        -- Calculate derived metrics
        case 
            when total_impressions > 0 then (total_engagement::float / total_impressions) * 100
            else 0
        end as overall_engagement_rate_percent,
        
        case 
            when total_posts > 0 then (posts_with_hashtags::float / total_posts) * 100
            else 0
        end as hashtag_usage_rate,
        
        case 
            when total_posts > 0 then (posts_with_mentions::float / total_posts) * 100
            else 0
        end as mention_usage_rate,
        
        case 
            when total_posts > 0 then (high_engagement_posts::float / total_posts) * 100
            else 0
        end as high_engagement_rate,
        
        case 
            when total_posts > 0 then (positive_posts::float / total_posts) * 100
            else 0
        end as positive_sentiment_rate,
        
        case 
            when total_posts > 0 then (negative_posts::float / total_posts) * 100
            else 0
        end as negative_sentiment_rate,
        
        -- Calculate engagement per user
        case 
            when unique_users > 0 then total_engagement::float / unique_users
            else 0
        end as engagement_per_user,
        
        -- Calculate engagement per post
        case 
            when unique_posts > 0 then total_engagement::float / unique_posts
            else 0
        end as engagement_per_post,
        
        -- Content quality score
        (avg_engagement_rate * 0.4 + avg_sentiment_score * 0.3 + (1 - avg_toxicity_score) * 0.3) as content_quality_score
        
    from daily_metrics
)

select * from final
