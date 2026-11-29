import importlib.util
import os
import django

dv = django.get_version()
has_psycopg = importlib.util.find_spec("psycopg") is not None
print(f"django-polymorphic OK: django={dv}, psycopg3={has_psycopg}")
exp = os.environ.get("EXPECT_DJANGO")
if exp:
    assert dv.startswith(exp), f"expected django {exp}*, got {dv}"
exp_pg = os.environ.get("EXPECT_PSYCOPG")
if exp_pg == "present":
    assert has_psycopg, "expected psycopg3 to be present"
elif exp_pg == "absent":
    assert not has_psycopg, "expected psycopg3 to be absent under group_psycopg2"
