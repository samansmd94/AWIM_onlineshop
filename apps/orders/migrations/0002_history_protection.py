from django.db import migrations

SQL = """
CREATE FUNCTION gj_protect_order_history() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION 'Historical records cannot be deleted' USING ERRCODE = '23514';
    END IF;
    IF TG_TABLE_NAME = 'orders_order' THEN
        IF (to_jsonb(NEW) - ARRAY['payment','fulfillment','tracking','notes']) IS DISTINCT FROM
           (to_jsonb(OLD) - ARRAY['payment','fulfillment','tracking','notes']) THEN
            RAISE EXCEPTION 'Commercial order snapshot is immutable' USING ERRCODE = '23514';
        END IF;
    ELSIF TG_TABLE_NAME = 'orders_inventoryreservation' THEN
        IF (to_jsonb(NEW) - 'state') IS DISTINCT FROM (to_jsonb(OLD) - 'state') THEN
            RAISE EXCEPTION 'Reservation identity is immutable' USING ERRCODE = '23514';
        END IF;
    ELSE
        RAISE EXCEPTION 'Historical record is immutable' USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END $$;
"""
TABLES = ('orders_order', 'orders_orderitem', 'orders_inventoryreservation', 'orders_orderstatushistory')


class Migration(migrations.Migration):
    dependencies = [('orders', '0001_initial')]
    operations = [migrations.RunSQL(SQL + '\n'.join(
        f'CREATE TRIGGER gj_history_guard BEFORE UPDATE OR DELETE ON {table} FOR EACH ROW EXECUTE FUNCTION gj_protect_order_history();'
        for table in TABLES
    ), '\n'.join(f'DROP TRIGGER gj_history_guard ON {table};' for table in TABLES) + 'DROP FUNCTION gj_protect_order_history();')]
