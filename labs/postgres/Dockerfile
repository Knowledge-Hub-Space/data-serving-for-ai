# PostgreSQL 17 kèm PL/Python, để Lab 3 viết được hàm gọi Gemini ngay trong SQL.
FROM postgres:17
RUN apt-get update \
 && apt-get install -y --no-install-recommends postgresql-plpython3-17 python3-requests \
 && rm -rf /var/lib/apt/lists/*
