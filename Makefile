PYTHON ?= python

.PHONY: install test train infer app portal-pipeline

install:
	$(PYTHON) -m pip install -r requirements.txt

test:
	$(PYTHON) -m pytest -q

train:
	$(PYTHON) scripts/train.py --input data/raw/despesas.csv --model-output models/isolation_forest.joblib --processed-output data/processed/despesas_processadas.csv

infer:
	$(PYTHON) scripts/infer.py --input data/processed/despesas_processadas.csv --model models/isolation_forest.joblib --output reports/ranking_anomalias.csv

app:
	streamlit run app/streamlit_app.py

portal-pipeline:
	$(PYTHON) scripts/run_portal_pipeline.py --token "$(TOKEN)" --ano $(ANO) --mes $(MES) --paginas $(PAGINAS) --tamanho-pagina $(TAMANHO_PAGINA) --top-k $(TOP_K)
