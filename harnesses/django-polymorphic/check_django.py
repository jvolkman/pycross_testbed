import importlib.util
import os
import django

exp = os.environ["EXPECT_DJANGO"]
exp_pg = os.environ["EXPECT_PSYCOPG"]

dv = django.get_version()
has_psycopg = importlib.util.find_spec("psycopg") is not None
print(f"django-polymorphic OK: django={dv}, psycopg3={has_psycopg}")
assert dv.startswith(exp), f"expected django {exp}*, got {dv}"
if exp_pg == "present":
    assert has_psycopg, "expected psycopg3 to be present"
elif exp_pg == "absent":
    assert not has_psycopg, "expected psycopg3 to be absent under group_psycopg2"
else:
    raise AssertionError(f"invalid EXPECT_PSYCOPG={exp_pg!r}")
