FROM python:3.12-slim
WORKDIR /app
COPY finance_agents ./finance_agents
COPY data ./data
COPY web ./web
RUN useradd --create-home demo
USER demo
EXPOSE 8000
CMD ["python", "-m", "finance_agents", "--host", "0.0.0.0"]
