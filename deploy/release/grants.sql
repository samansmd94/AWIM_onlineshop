BEGIN;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO awim_runtime;
REVOKE INSERT, UPDATE, DELETE ON django_migrations, django_content_type, auth_permission FROM awim_runtime;
REVOKE UPDATE, DELETE ON django_admin_log, catalog_commercialchange, orders_operationalevent FROM awim_runtime;
REVOKE DELETE ON payments_paymentattempt, payments_mockreceipt, orders_order, orders_orderitem, orders_orderstatushistory FROM awim_runtime;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA public TO awim_runtime;
COMMIT;
