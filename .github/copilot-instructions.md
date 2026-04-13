# Workflow

The environment variable `DEPS_IMAGE` contains the Docker image with all dependencies pre-installed.
**All project code and tests MUST run inside this container:**

```bash
docker run --rm -v "$(pwd):/repo" -w /repo "$DEPS_IMAGE" python3 -m pytest tests/test_appctx.py::test_app_ctx_globals_methods tests/test_basic.py::test_g_iteration_protocol -xvs
```

Do NOT `pip install` on the host — the container already has everything.
Make sure all tests passed after making changes.
