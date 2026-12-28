PYTHON ?= python3
PY = .venv/bin/python
RUN ?= runs/acceptance
REVISION ?= local
export OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export OMP_NUM_THREADS=1

.PHONY: bootstrap demo test acceptance verify release
bootstrap:
	uv venv --no-project --python $(PYTHON) .venv
	uv pip install --python $(PY) --require-hashes -r requirements.lock
	uv pip install --python $(PY) --no-deps .

demo:
	$(PY) -m panorama serve

test:
	$(PY) -m unittest discover -s tests -v

acceptance:
	$(PY) -m panorama acceptance $(RUN) --revision $(REVISION)

verify:
	$(PY) -m panorama verify $(RUN) --revision $(REVISION) --controls

release:
	$(PY) -m scripts.release --revision $(REVISION) --output $(RUN)
