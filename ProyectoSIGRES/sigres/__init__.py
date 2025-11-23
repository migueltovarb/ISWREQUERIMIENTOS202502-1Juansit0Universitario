try:
    from django.template.context import Context
    def _patched_copy(self):
        dup = Context({})
        try:
            dup.dicts = self.dicts[:]
            dup.render_context = self.render_context
        except Exception:
            pass
        return dup
    Context.__copy__ = _patched_copy
except Exception:
    pass
