from django.db import migrations

SQL = """
CREATE FUNCTION gj_payment_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION 'Payment history cannot be deleted' USING ERRCODE = '23514';
    END IF;
    IF TG_TABLE_NAME = 'payments_mockreceipt' THEN
        RAISE EXCEPTION 'Receipt immutable' USING ERRCODE = '23514';
    END IF;
    IF (to_jsonb(NEW) - ARRAY['state','authority','reference','verified_at','response_code','failure'])
       IS DISTINCT FROM
       (to_jsonb(OLD) - ARRAY['state','authority','reference','verified_at','response_code','failure'])
       OR (OLD.authority IS NOT NULL AND NEW.authority IS DISTINCT FROM OLD.authority)
       OR (OLD.state IN ('verified','reconcile','failed','cancelled') AND NEW IS DISTINCT FROM OLD)
    THEN
        RAISE EXCEPTION 'Payment history immutable' USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER gj_payment_guard BEFORE UPDATE OR DELETE ON payments_paymentattempt
FOR EACH ROW EXECUTE FUNCTION gj_payment_guard();
CREATE TRIGGER gj_receipt_guard BEFORE UPDATE OR DELETE ON payments_mockreceipt
FOR EACH ROW EXECUTE FUNCTION gj_payment_guard();
"""
REVERSE = """
DROP TRIGGER gj_receipt_guard ON payments_mockreceipt;
DROP TRIGGER gj_payment_guard ON payments_paymentattempt;
DROP FUNCTION gj_payment_guard();
"""


class Migration(migrations.Migration):
    dependencies = [("payments", "0001_initial")]
    operations = [migrations.RunSQL(SQL, REVERSE)]
