# NOT CLEARED FOR EXTERNAL DISTRIBUTION

Restricted local verification only. No license change or authority to share. The supported environment is specified in PLATFORM_QUALIFICATION.md. Before extraction compare the archive SHA-256 to the separate trusted receipt. Work inside a new private directory. Use a trusted archive and a regular, unprivileged account. Do not run code from an unknown package to decide whether to trust it.

From the extracted directory, using an already-provisioned uv and compatible local CPython, choose an unused environment path outside the kit.

~~~sh
umask 077
python3 -I -B verify.py
uv venv --offline --no-cache --python 3.12 ../pilot-env
PY=../pilot-env/bin/python
uv pip install --offline --no-cache --python "$PY" --no-deps ./*.whl
export PYTHONDONTWRITEBYTECODE=1
$PY validate.py ../validation
$PY workflow_test.py ./stericx ../controls
~~~

A local Python with venv and pip can instead use `python3 -m venv ../pilot-env` and `../pilot-env/bin/python -m pip --isolated install --disable-pip-version-check --no-index --no-cache-dir --no-deps ./*.whl`. The normal wheel needs no optional scientific packages. The CLI runs without Python. Read SUPPORTED_SCOPE.md, SECURITY_QUALIFICATION.md and DATA_PRIVACY.md before private use. Keep the original extracted kit unchanged for verification. Run examples in a separate working copy if writing outputs inside it.

Uninstall with `uv pip uninstall --offline --python "$PY" stericx` or remove the dedicated virtual environment. Remove only your own extracted directory and authorized job outputs after required retention. No global uninstall needed. Documentation references to historical repository records identify evidence outside the package. Those datasets are excluded.
