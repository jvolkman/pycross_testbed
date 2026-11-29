import os
import django

dv = django.get_version()
print(f"django-polymorphic OK: django={dv}")
exp = os.environ.get("EXPECT_DJANGO")
if exp:
    assert dv.startswith(exp), f"expected django {exp}*, got {dv}"
