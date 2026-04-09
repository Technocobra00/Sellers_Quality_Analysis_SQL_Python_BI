-- Запрос 1: 10 продавцов с наибольшим числом плохих отзывов

SELECT 
    s.seller_id,
    COUNT(*) as total_orders,
    AVG(r.review_score) as avg_score,
    COUNT(CASE WHEN r.review_score <= 2 THEN 1 END) as bad_reviews
FROM sellers s
JOIN items i ON s.seller_id = i.seller_id
JOIN orders o ON i.order_id = o.order_id
JOIN reviews r ON o.order_id = r.order_id
GROUP BY s.seller_id
ORDER BY bad_reviews DESC
LIMIT 10;

-- Запрос 2: Влияет ли задержка доставки на оценку

SELECT 
    CASE 
        WHEN julianday(o.order_delivered_customer_date) - julianday(o.order_estimated_delivery_date) > 0 THEN 'С задержкой'
        ELSE 'Без задержки'
    END as delivery_status,
    AVG(r.review_score) as avg_score,
    COUNT(*) as total_orders
FROM orders o
JOIN reviews r ON o.order_id = r.order_id
WHERE o.order_delivered_customer_date IS NOT NULL
GROUP BY delivery_status;

-- Запрос 3: 10 продавцов с самой большой долей задержек

SELECT 
    s.seller_id,
    COUNT(*) as total_orders,
    SUM(CASE 
        WHEN julianday(o.order_delivered_customer_date) - julianday(o.order_estimated_delivery_date) > 0 THEN 1 
        ELSE 0 
    END) as delayed_orders,
    ROUND(100.0 * SUM(CASE 
        WHEN julianday(o.order_delivered_customer_date) - julianday(o.order_estimated_delivery_date) > 0 THEN 1 
        ELSE 0 
    END) / COUNT(*), 2) as delay_percentage
FROM sellers s
JOIN items i ON s.seller_id = i.seller_id
JOIN orders o ON i.order_id = o.order_id
WHERE o.order_delivered_customer_date IS NOT NULL
GROUP BY s.seller_id
HAVING total_orders >= 10
ORDER BY delay_percentage DESC
LIMIT 10;

-- Запрос 4: Продавцы с задержками < 10%, но средняя оценка < 3

SELECT 
    s.seller_id,
    COUNT(*) as total_orders,
    ROUND(AVG(r.review_score), 2) as avg_score,
    COUNT(CASE WHEN r.review_score <= 2 THEN 1 END) as bad_reviews,
    ROUND(100.0 * SUM(CASE 
        WHEN julianday(o.order_delivered_customer_date) - julianday(o.order_estimated_delivery_date) > 0 THEN 1 
        ELSE 0 
    END) / COUNT(*), 1) as delay_percent
FROM sellers s
JOIN items i ON s.seller_id = i.seller_id
JOIN orders o ON i.order_id = o.order_id
JOIN reviews r ON o.order_id = r.order_id
WHERE o.order_delivered_customer_date IS NOT NULL
GROUP BY s.seller_id
HAVING total_orders >= 10 AND delay_percent < 10 AND avg_score < 3
ORDER BY bad_reviews DESC
LIMIT 10;

-- Запрос 5: Средняя оценка в зависимости от объема заказов продавца

SELECT 
    CASE 
        WHEN total_orders <= 10 THEN 'маленький (1-10)'
        WHEN total_orders <= 50 THEN 'средний (11-50)'
        WHEN total_orders <= 200 THEN 'крупный (51-200)'
        ELSE 'очень крупный (200+)'
    END as seller_size,
    ROUND(AVG(real_avg_score), 2) as avg_score,
    COUNT(*) as sellers_count,
    SUM(total_bad_reviews) as total_bad_reviews
FROM (
    SELECT 
        s.seller_id,
        COUNT(*) as total_orders,
        AVG(r.review_score) as real_avg_score,
        COUNT(CASE WHEN r.review_score <= 2 THEN 1 END) as total_bad_reviews
    FROM sellers s
    JOIN items i ON s.seller_id = i.seller_id
    JOIN orders o ON i.order_id = o.order_id
    JOIN reviews r ON o.order_id = r.order_id
    GROUP BY s.seller_id
)
GROUP BY seller_size
ORDER BY 
    CASE seller_size
        WHEN 'маленький (1-10)' THEN 1
        WHEN 'средний (11-50)' THEN 2
        WHEN 'крупный (51-200)' THEN 3
        ELSE 4
    END