import pytest
from django.contrib.auth.hashers import check_password, make_password
from django.db import connection
from django.db.migrations.executor import MigrationExecutor


@pytest.mark.django_db(transaction=True)
def test_domestic_mobile_migration_preserves_staff_record():
    previous = [("accounts", "0002_localize_user_labels")]
    target = [("accounts", "0003_domestic_mobile")]
    executor = MigrationExecutor(connection)
    latest = executor.loader.graph.leaf_nodes()
    executor.migrate(previous)
    try:
        apps = executor.loader.project_state(previous).apps
        old_user = apps.get_model("accounts", "User")
        group = apps.get_model("auth", "Group").objects.create(name="migration-test")
        password = make_password("staff-test-password")
        user = old_user.objects.create(
            mobile="+989123456789",
            password=password,
            is_staff=True,
            is_superuser=True,
            first_name="Migration",
            email="migration@example.test",
        )
        user.groups.add(group)

        executor = MigrationExecutor(connection)
        executor.migrate(target)
        new_user = executor.loader.project_state(target).apps.get_model("accounts", "User")
        migrated = new_user.objects.get(pk=user.pk)
        assert migrated.mobile == "09123456789"
        assert migrated.password == password
        assert check_password("staff-test-password", migrated.password)
        assert migrated.is_staff and migrated.is_superuser
        assert migrated.first_name == user.first_name
        assert migrated.email == user.email
        assert migrated.groups.get().pk == group.pk

        MigrationExecutor(connection).migrate(previous)
        assert old_user.objects.get(pk=user.pk).mobile == "+989123456789"
    finally:
        MigrationExecutor(connection).migrate(latest)
