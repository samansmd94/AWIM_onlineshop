from django.db import migrations

SQL = """
CREATE OR REPLACE FUNCTION gj_invalidate_review_eligibility() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
    affected_order bigint;
    affected_customer bigint;
    candidate record;
    replacement bigint;
BEGIN
    IF TG_TABLE_NAME = 'orders_order' THEN
        affected_order := NEW.id;
    ELSE
        SELECT order_id INTO affected_order FROM orders_orderitem WHERE id=NEW.item_id;
    END IF;
    SELECT customer_id INTO affected_customer FROM orders_order WHERE id=affected_order;
    FOR candidate IN
        SELECT r.id, r.product_id, r.published_id
        FROM reviews_review r
        WHERE r.customer_id=affected_customer
          AND EXISTS (SELECT 1 FROM orders_orderitem i WHERE i.order_id=affected_order
                      AND i.snapshot->'product'=to_jsonb(r.product_id))
        ORDER BY r.id FOR UPDATE
    LOOP
        SELECT i.id INTO replacement FROM orders_orderitem i
            JOIN orders_order o ON o.id=i.order_id
            JOIN catalog_variant v ON v.id=i.variant_id
            WHERE o.customer_id=affected_customer AND o.payment='paid'
              AND o.fulfillment IN ('pending','confirmed','processing','shipped','delivered') AND v.product_id=candidate.product_id
              AND i.snapshot->'product'=to_jsonb(candidate.product_id)
              AND EXISTS (SELECT 1 FROM payments_paymentattempt p WHERE p.order_id=o.id
                  AND p.state='verified' AND p.amount=o.total AND p.currency='IRT'
                  AND p.verified_at IS NOT NULL
                  AND ((p.provider='zarinpal' AND p.environment='production'
                        AND p.response_code IN ('100','101')
                        AND p.merchant_fingerprint ~ '^[0-9a-f]{64}$'
                        AND p.authority ~ '^A[A-Za-z0-9]{35}$'
                        AND p.reference ~ '^[1-9][0-9]*$')
                       OR (current_setting('green_jewelry.allow_test_review_payments', true) = 'on'
                           AND ((p.provider='mock' AND p.environment='test')
                                OR (p.provider='zarinpal' AND p.environment='sandbox')))))
              AND NOT EXISTS (SELECT 1 FROM orders_orderitem oi
                  LEFT JOIN orders_inventoryreservation ir ON ir.item_id=oi.id
                  WHERE oi.order_id=o.id AND ir.state IS DISTINCT FROM 'consumed')
            ORDER BY (SELECT MAX(p.verified_at) FROM payments_paymentattempt p
                WHERE p.order_id=o.id AND p.state='verified' AND p.amount=o.total
                AND p.currency='IRT' AND p.verified_at IS NOT NULL
                AND ((p.provider='zarinpal' AND p.environment='production'
                        AND p.response_code IN ('100','101')
                        AND p.merchant_fingerprint ~ '^[0-9a-f]{64}$'
                        AND p.authority ~ '^A[A-Za-z0-9]{35}$'
                        AND p.reference ~ '^[1-9][0-9]*$')
                       OR (current_setting('green_jewelry.allow_test_review_payments', true) = 'on'
                           AND ((p.provider='mock' AND p.environment='test')
                                OR (p.provider='zarinpal' AND p.environment='sandbox'))))) DESC,
                o.id DESC, i.id DESC LIMIT 1;
        IF candidate.published_id IS NOT NULL AND replacement IS NULL THEN
            UPDATE reviews_review SET published_id=NULL, updated_at=statement_timestamp()
                WHERE id=candidate.id;
            UPDATE reviews_reviewrevision SET state='superseded' WHERE id=candidate.published_id;
            INSERT INTO reviews_reviewmoderationhistory
                (review_id,revision_id,actor_id,evidence_id,action,reason,created_at)
                VALUES (candidate.id,candidate.published_id,NULL,NULL,'invalidate',
                        'خرید معتبر باقی نمانده است',statement_timestamp());
        ELSIF candidate.published_id IS NOT NULL AND replacement IS NOT NULL
            AND NOT EXISTS (
                SELECT 1 FROM reviews_reviewmoderationhistory h
                WHERE h.review_id=candidate.id AND h.evidence_id=replacement
            ) THEN
            INSERT INTO reviews_reviewmoderationhistory
                (review_id,revision_id,actor_id,evidence_id,action,reason,created_at)
                VALUES (candidate.id,candidate.published_id,NULL,replacement,'evidence',
                        'مدرک خرید معتبر دیگر',statement_timestamp());
        END IF;
    END LOOP;
    RETURN NEW;
END $$;
"""

REVERSE = """
CREATE OR REPLACE FUNCTION gj_invalidate_review_eligibility() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
    affected_order bigint;
    affected_customer bigint;
    candidate record;
    replacement bigint;
BEGIN
    IF TG_TABLE_NAME = 'orders_order' THEN
        affected_order := NEW.id;
    ELSE
        SELECT order_id INTO affected_order FROM orders_orderitem WHERE id=NEW.item_id;
    END IF;
    SELECT customer_id INTO affected_customer FROM orders_order WHERE id=affected_order;
    FOR candidate IN
        SELECT r.id, r.product_id, r.published_id
        FROM reviews_review r
        WHERE r.customer_id=affected_customer
          AND EXISTS (SELECT 1 FROM orders_orderitem i WHERE i.order_id=affected_order
                      AND i.snapshot->'product'=to_jsonb(r.product_id))
        ORDER BY r.id FOR UPDATE
    LOOP
        SELECT i.id INTO replacement FROM orders_orderitem i
            JOIN orders_order o ON o.id=i.order_id
            JOIN catalog_variant v ON v.id=i.variant_id
            WHERE o.customer_id=affected_customer AND o.payment='paid'
              AND o.fulfillment IN ('pending','confirmed','processing','shipped','delivered') AND v.product_id=candidate.product_id
              AND i.snapshot->'product'=to_jsonb(candidate.product_id)
              AND EXISTS (SELECT 1 FROM payments_paymentattempt p WHERE p.order_id=o.id
                  AND p.state='verified' AND p.amount=o.total AND p.currency='IRT'
                  AND p.verified_at IS NOT NULL
                  AND current_setting('green_jewelry.allow_test_review_payments', true) = 'on'
                  AND ((p.provider='mock' AND p.environment='test')
                       OR (p.provider='zarinpal' AND p.environment='sandbox')))
              AND NOT EXISTS (SELECT 1 FROM orders_orderitem oi
                  LEFT JOIN orders_inventoryreservation ir ON ir.item_id=oi.id
                  WHERE oi.order_id=o.id AND ir.state IS DISTINCT FROM 'consumed')
            ORDER BY (SELECT MAX(p.verified_at) FROM payments_paymentattempt p
                WHERE p.order_id=o.id AND p.state='verified' AND p.amount=o.total
                AND p.currency='IRT' AND ((p.provider='mock' AND p.environment='test')
                OR (p.provider='zarinpal' AND p.environment='sandbox'))) DESC,
                o.id DESC, i.id DESC LIMIT 1;
        IF candidate.published_id IS NOT NULL AND replacement IS NULL THEN
            UPDATE reviews_review SET published_id=NULL, updated_at=statement_timestamp()
                WHERE id=candidate.id;
            UPDATE reviews_reviewrevision SET state='superseded' WHERE id=candidate.published_id;
            INSERT INTO reviews_reviewmoderationhistory
                (review_id,revision_id,actor_id,evidence_id,action,reason,created_at)
                VALUES (candidate.id,candidate.published_id,NULL,NULL,'invalidate',
                        'خرید معتبر باقی نمانده است',statement_timestamp());
        ELSIF candidate.published_id IS NOT NULL AND replacement IS NOT NULL
            AND NOT EXISTS (
                SELECT 1 FROM reviews_reviewmoderationhistory h
                WHERE h.review_id=candidate.id AND h.evidence_id=replacement
            ) THEN
            INSERT INTO reviews_reviewmoderationhistory
                (review_id,revision_id,actor_id,evidence_id,action,reason,created_at)
                VALUES (candidate.id,candidate.published_id,NULL,replacement,'evidence',
                        'مدرک خرید معتبر دیگر',statement_timestamp());
        END IF;
    END LOOP;
    RETURN NEW;
END $$;
"""


class Migration(migrations.Migration):
    dependencies = [("reviews", "0008_alter_review_options_and_more"), ("payments", "0004_paymentattempt_merchant_fingerprint")]
    operations = [migrations.RunSQL(SQL, REVERSE)]
