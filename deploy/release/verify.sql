BEGIN;
DO $$
BEGIN
    IF current_database() <> 'awim' OR current_user <> 'awim_runtime'
       OR EXISTS (SELECT FROM pg_roles WHERE rolname = current_user AND
                  (rolsuper OR rolcreatedb OR rolcreaterole OR rolbypassrls OR rolreplication))
       OR pg_has_role('awim_owner','MEMBER')
       OR has_database_privilege('awim','CREATE,TEMP')
       OR has_schema_privilege('public','CREATE')
       OR has_table_privilege('django_migrations','INSERT,UPDATE,DELETE')
       OR has_table_privilege('payments_paymentattempt','TRUNCATE,TRIGGER,DELETE')
       OR EXISTS (SELECT FROM pg_tables WHERE schemaname='public' AND tableowner <> 'awim_owner')
       OR (SELECT count(DISTINCT tgname) FROM pg_trigger WHERE tgenabled='O'
           AND tgname IN ('gj_history_guard','gj_payment_guard','gj_receipt_guard',
                          'gj_review_guard','catalog_change_guard')) <> 5
    THEN RAISE EXCEPTION 'Invalid runtime privileges or missing history protections';
    END IF;
END $$;
INSERT INTO django_session VALUES ('awimrehearsalprobe', '', now());
UPDATE django_session SET session_data='probe' WHERE session_key='awimrehearsalprobe';
DELETE FROM django_session WHERE session_key='awimrehearsalprobe';
ROLLBACK;
