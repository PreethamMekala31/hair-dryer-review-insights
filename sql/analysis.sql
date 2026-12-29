-- Queries behind the dashboard. :source is 'rules' or 'llm'.

-- name: overview
SELECT COUNT(*)                                            AS reviews,
       COUNT(DISTINCT product_parent)                      AS products,
       ROUND(AVG(star_rating), 2)                          AS avg_stars,
       SUM(star_rating <= 3)                               AS low_star,
       MIN(review_date) AS first_date, MAX(review_date)    AS last_date
FROM reviews;

-- name: complaints
-- Share of low-star reviews that mention each complaint. A review can count in several.
SELECT t.tag,
       COUNT(*)                                                                    AS reviews,
       1.0 * COUNT(*) / (SELECT COUNT(*) FROM reviews WHERE star_rating <= 3)      AS share,
       AVG(r.star_rating)                                                          AS avg_stars
FROM tags t JOIN reviews r USING (review_id)
WHERE t.source = :source
GROUP BY t.tag
ORDER BY reviews DESC;

-- name: products
-- One row per product with at least 100 reviews.
WITH flags AS (
    SELECT review_id,
           MAX(tag = 'failure') AS failure,
           MAX(tag = 'safety')  AS safety
    FROM tags WHERE source = :source GROUP BY review_id
)
SELECT r.product_parent,
       MIN(r.title)                        AS title,
       MIN(r.brand)                        AS brand,
       COUNT(*)                            AS reviews,
       AVG(r.star_rating)                  AS avg_stars,
       SUM(r.star_rating <= 3)             AS low_star,
       SUM(COALESCE(f.failure, 0))         AS failure_n,
       SUM(COALESCE(f.safety, 0))          AS safety_n,
       SUM(r.verified)                     AS verified,
       SUM(r.verified * COALESCE(f.safety, 0)) AS safety_verified_n
FROM reviews r LEFT JOIN flags f USING (review_id)
GROUP BY r.product_parent
HAVING COUNT(*) >= 100
ORDER BY 1.0 * failure_n / COUNT(*) DESC;

-- name: by_year
SELECT SUBSTR(review_date, 1, 4) AS year, COUNT(*) AS reviews, AVG(star_rating <= 3) AS low_share
FROM reviews GROUP BY year HAVING COUNT(*) >= 100 ORDER BY year;
