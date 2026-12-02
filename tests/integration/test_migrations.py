"""Миграции должны применяться, откатываться и снова применяться."""

import re
from pathlib import Path

from alembic import command
from alembic.config import Config

ROOT = Path(__file__).resolve().parent.parent.parent


def test_upgrade_downgrade_upgrade(postgres_container) -> None:
    config = Config(str(ROOT / "alembic.ini"))
    config.set_main_option("script_location", str(ROOT / "migrations"))
    config.set_main_option("sqlalchemy.url", postgres_container.get_connection_url())

    for _ in range(3):
        command.upgrade(config, "head")
        command.downgrade(config, "base")

    command.upgrade(config, "head")


def test_every_migration_has_a_downgrade() -> None:
    for path in (ROOT / "migrations" / "versions").glob("*.py"):
        text = path.read_text()
        body = re.search(r"def downgrade\(\) -> None:(.*?)(?=\ndef |\Z)", text, re.S)
        assert body, f"{path.name}: нет функции downgrade"
        # Check for standalone 'pass' statement, not just the letters 'pass' in a word
        assert not re.search(r"^\s*pass\s*$", body.group(1), re.MULTILINE), (
            f"{path.name}: downgrade пустой"
        )
