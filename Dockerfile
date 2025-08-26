FROM python:3.12.6-bookworm

WORKDIR /app

RUN pip install --upgrade pip wheel

COPY req.txt ./req.txt

RUN pip install -r req.txt

COPY app .

RUN chmod +x prestart.sh

ENTRYPOINT [ "./prestart.sh" ]
CMD ["python", "main.py"]