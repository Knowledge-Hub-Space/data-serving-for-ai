# JupyterLab cho lab: notebook, dbt, MetricFlow và agent chạy cùng một môi trường.
FROM quay.io/jupyter/minimal-notebook:python-3.12
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# Feast (Lab 8b) chạy trong môi trường riêng: trong JupyterLab chọn kernel "Feast", trong terminal gọi /opt/conda/envs/feast/bin/feast.
COPY requirements-feast.txt /tmp/requirements-feast.txt
RUN python -m venv /opt/conda/envs/feast \
 && /opt/conda/envs/feast/bin/pip install --no-cache-dir -r /tmp/requirements-feast.txt \
 && /opt/conda/envs/feast/bin/python -m ipykernel install --prefix /opt/conda --name feast --display-name "Feast"
