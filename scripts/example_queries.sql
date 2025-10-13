-- Example SQL Queries for Social Media Engagement Data Platform
-- These queries demonstrate various analytics use cases

-- ==============================================
-- ENGAGEMENT ANALYTICS
-- ==============================================

-- 1. Top 10 Most Engaging Posts
SELECT 
    post_id,
    platform,
    brand_name,
    product_name,
    engagement_rate,
    total_engagement,
    sentiment_score,
    text_content
FROM analytics.fact_posts 
ORDER BY engagement_rate DESC 
LIMIT 10;

-- 2. Daily Engagement Trends (Last 30 Days)
SELECT 
    post_date,
    SUM(total_engagement) as daily_engagement,
    COUNT(*) as post_count,
    AVG(engagement_rate) as avg_engagement_rate,
    SUM(likes_count) as total_likes,
    SUM(shares_count) as total_shares,
    SUM(comments_count) as total_comments
FROM analytics.daily_engagement_metrics 
WHERE post_date >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY post_date 
ORDER BY post_date;

-- 3. Platform Performance Comparison
SELECT 
    platform,
    COUNT(*) as post_count,
    AVG(engagement_rate) as avg_engagement_rate,
    SUM(total_engagement) as total_engagement,
    AVG(sentiment_score) as avg_sentiment,
    COUNT(DISTINCT user_id) as unique_users
FROM analytics.fact_posts 
GROUP BY platform
ORDER BY avg_engagement_rate DESC;

-- ==============================================
-- BRAND & CAMPAIGN ANALYTICS
-- ==============================================

-- 4. Top Performing Brands
SELECT 
    brand_name,
    COUNT(*) as post_count,
    AVG(engagement_rate) as avg_engagement_rate,
    SUM(total_engagement) as total_engagement,
    AVG(sentiment_score) as avg_sentiment,
    COUNT(DISTINCT user_id) as unique_users
FROM analytics.fact_posts 
WHERE brand_name IS NOT NULL
GROUP BY brand_name 
HAVING COUNT(*) >= 10
ORDER BY avg_engagement_rate DESC
LIMIT 20;

-- 5. Campaign Performance Analysis
SELECT 
    campaign_name,
    campaign_phase,
    COUNT(*) as post_count,
    AVG(engagement_rate) as avg_engagement_rate,
    SUM(total_engagement) as total_engagement,
    AVG(sentiment_score) as avg_sentiment
FROM analytics.fact_posts 
WHERE campaign_name IS NOT NULL
GROUP BY campaign_name, campaign_phase
ORDER BY avg_engagement_rate DESC;

-- 6. Product Performance
SELECT 
    product_name,
    brand_name,
    COUNT(*) as post_count,
    AVG(engagement_rate) as avg_engagement_rate,
    SUM(total_engagement) as total_engagement,
    AVG(sentiment_score) as avg_sentiment
FROM analytics.fact_posts 
WHERE product_name IS NOT NULL
GROUP BY product_name, brand_name
HAVING COUNT(*) >= 5
ORDER BY avg_engagement_rate DESC
LIMIT 15;

-- ==============================================
-- USER ANALYTICS
-- ==============================================

-- 7. User Engagement Tiers
SELECT 
    engagement_tier,
    COUNT(*) as user_count,
    AVG(total_posts) as avg_posts_per_user,
    AVG(avg_engagement_rate) as avg_engagement_rate,
    AVG(total_likes + total_shares + total_comments) as avg_total_engagement
FROM analytics.dim_users 
GROUP BY engagement_tier
ORDER BY 
    CASE engagement_tier 
        WHEN 'High Engager' THEN 1
        WHEN 'Medium Engager' THEN 2
        WHEN 'Low Engager' THEN 3
    END;

-- 8. Most Active Users
SELECT 
    user_id,
    location,
    total_posts,
    avg_engagement_rate,
    total_likes + total_shares + total_comments as total_engagement,
    platforms_used,
    brands_interacted_with,
    activity_level
FROM analytics.dim_users 
ORDER BY total_posts DESC
LIMIT 20;

-- 9. User Geographic Distribution
SELECT 
    geographic_region,
    COUNT(*) as user_count,
    AVG(total_posts) as avg_posts_per_user,
    AVG(avg_engagement_rate) as avg_engagement_rate,
    AVG(avg_sentiment_score) as avg_sentiment
FROM analytics.dim_users 
GROUP BY geographic_region
ORDER BY user_count DESC;

-- ==============================================
-- HASHTAG ANALYTICS
-- ==============================================

-- 10. Top Performing Hashtags
SELECT 
    hashtag,
    usage_count,
    unique_posts,
    unique_users,
    avg_engagement_rate,
    popularity_tier,
    engagement_tier,
    sentiment_profile,
    most_common_topic
FROM analytics.dim_hashtags 
WHERE usage_count >= 5
ORDER BY avg_engagement_rate DESC
LIMIT 25;

-- 11. Trending Hashtags (Recent Usage)
SELECT 
    hashtag,
    usage_count,
    avg_engagement_rate,
    first_used,
    last_used,
    trend_status,
    most_common_platform
FROM analytics.dim_hashtags 
WHERE last_used >= CURRENT_DATE - INTERVAL '7 days'
ORDER BY usage_count DESC
LIMIT 20;

-- 12. Hashtag Categories Performance
SELECT 
    hashtag_category,
    COUNT(*) as hashtag_count,
    AVG(usage_count) as avg_usage,
    AVG(avg_engagement_rate) as avg_engagement_rate,
    SUM(usage_count) as total_usage
FROM analytics.dim_hashtags 
GROUP BY hashtag_category
ORDER BY avg_engagement_rate DESC;

-- ==============================================
-- SENTIMENT & EMOTION ANALYTICS
-- ==============================================

-- 13. Sentiment Distribution by Platform
SELECT 
    platform,
    sentiment_category,
    COUNT(*) as post_count,
    AVG(engagement_rate) as avg_engagement_rate,
    AVG(sentiment_score) as avg_sentiment_score
FROM analytics.fact_posts 
GROUP BY platform, sentiment_category
ORDER BY platform, sentiment_category;

-- 14. Emotion Type Analysis
SELECT 
    emotion_type,
    COUNT(*) as post_count,
    AVG(engagement_rate) as avg_engagement_rate,
    AVG(sentiment_score) as avg_sentiment_score,
    AVG(toxicity_score) as avg_toxicity_score
FROM analytics.fact_posts 
GROUP BY emotion_type
ORDER BY avg_engagement_rate DESC;

-- 15. Sentiment vs Engagement Correlation
SELECT 
    sentiment_category,
    COUNT(*) as post_count,
    AVG(engagement_rate) as avg_engagement_rate,
    AVG(likes_count) as avg_likes,
    AVG(shares_count) as avg_shares,
    AVG(comments_count) as avg_comments
FROM analytics.fact_posts 
GROUP BY sentiment_category
ORDER BY avg_engagement_rate DESC;

-- ==============================================
-- TIME-BASED ANALYTICS
-- ==============================================

-- 16. Hourly Engagement Patterns
SELECT 
    post_hour,
    COUNT(*) as post_count,
    AVG(engagement_rate) as avg_engagement_rate,
    SUM(total_engagement) as total_engagement,
    posting_time_category
FROM analytics.fact_posts 
GROUP BY post_hour, posting_time_category
ORDER BY post_hour;

-- 17. Day of Week Performance
SELECT 
    day_of_week,
    COUNT(*) as post_count,
    AVG(engagement_rate) as avg_engagement_rate,
    SUM(total_engagement) as total_engagement,
    AVG(sentiment_score) as avg_sentiment
FROM analytics.fact_posts 
GROUP BY day_of_week
ORDER BY 
    CASE day_of_week 
        WHEN 'Monday' THEN 1
        WHEN 'Tuesday' THEN 2
        WHEN 'Wednesday' THEN 3
        WHEN 'Thursday' THEN 4
        WHEN 'Friday' THEN 5
        WHEN 'Saturday' THEN 6
        WHEN 'Sunday' THEN 7
    END;

-- ==============================================
-- CONTENT ANALYTICS
-- ==============================================

-- 18. Topic Category Performance
SELECT 
    topic_category,
    COUNT(*) as post_count,
    AVG(engagement_rate) as avg_engagement_rate,
    SUM(total_engagement) as total_engagement,
    AVG(sentiment_score) as avg_sentiment,
    AVG(hashtag_count) as avg_hashtags,
    AVG(mention_count) as avg_mentions
FROM analytics.fact_posts 
GROUP BY topic_category
ORDER BY avg_engagement_rate DESC;

-- 19. Content Length vs Engagement
SELECT 
    CASE 
        WHEN length(text_content) < 50 THEN 'Short (<50)'
        WHEN length(text_content) < 100 THEN 'Medium (50-100)'
        WHEN length(text_content) < 200 THEN 'Long (100-200)'
        ELSE 'Very Long (200+)'
    END as content_length_category,
    COUNT(*) as post_count,
    AVG(engagement_rate) as avg_engagement_rate,
    AVG(sentiment_score) as avg_sentiment
FROM analytics.fact_posts 
GROUP BY 
    CASE 
        WHEN length(text_content) < 50 THEN 'Short (<50)'
        WHEN length(text_content) < 100 THEN 'Medium (50-100)'
        WHEN length(text_content) < 200 THEN 'Long (100-200)'
        ELSE 'Very Long (200+)'
    END
ORDER BY avg_engagement_rate DESC;

-- ==============================================
-- ADVANCED ANALYTICS
-- ==============================================

-- 20. Cross-Platform User Analysis
SELECT 
    user_id,
    COUNT(DISTINCT platform) as platforms_used,
    STRING_AGG(DISTINCT platform, ', ') as platform_list,
    COUNT(*) as total_posts,
    AVG(engagement_rate) as avg_engagement_rate
FROM analytics.fact_posts 
GROUP BY user_id
HAVING COUNT(DISTINCT platform) > 1
ORDER BY platforms_used DESC, total_posts DESC
LIMIT 20;

-- 21. Brand Sentiment Analysis
SELECT 
    brand_name,
    COUNT(*) as total_posts,
    COUNT(CASE WHEN sentiment_category = 'Positive' THEN 1 END) as positive_posts,
    COUNT(CASE WHEN sentiment_category = 'Negative' THEN 1 END) as negative_posts,
    COUNT(CASE WHEN sentiment_category = 'Neutral' THEN 1 END) as neutral_posts,
    ROUND(
        COUNT(CASE WHEN sentiment_category = 'Positive' THEN 1 END)::float / COUNT(*) * 100, 2
    ) as positive_percentage,
    AVG(engagement_rate) as avg_engagement_rate
FROM analytics.fact_posts 
WHERE brand_name IS NOT NULL
GROUP BY brand_name
HAVING COUNT(*) >= 10
ORDER BY positive_percentage DESC;

-- 22. Engagement Quality Analysis
SELECT 
    engagement_quality,
    COUNT(*) as post_count,
    AVG(engagement_rate) as avg_engagement_rate,
    AVG(sentiment_score) as avg_sentiment_score,
    AVG(toxicity_score) as avg_toxicity_score,
    AVG(hashtag_count) as avg_hashtags,
    AVG(mention_count) as avg_mentions
FROM analytics.fact_posts 
GROUP BY engagement_quality
ORDER BY avg_engagement_rate DESC;
