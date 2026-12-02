# URL Shortener + Analytics

Aplicação web desenvolvida com **FastAPI**, **SQLAlchemy**, **SQLite** e **Tailwind CSS** para encurtamento de URLs, redirecionamento com registo de acessos e consulta de métricas em tempo real.

🔗 **Demo ao vivo:** https://url-shortener-analytics-yj0v.onrender.com

## Funcionalidades

* **Encurtamento de URLs:** geração automática de códigos curtos ou definição de `custom_code` opcional.
* **Proteção e validação:** bloqueio de códigos reservados (como `/api` e `/docs`), prevenção de códigos duplicados e validação de formatos inválidos.
* **Redirecionamento e analytics:** contagem total de cliques, histórico diário (`clicks_by_day`), principais origens (`referrer`) e registo dos últimos acessos com `user_agent` e data/hora.
* **Interface web interativa:** painel para criar links, copiar URLs curtas, atualizar métricas e visualizar estatísticas sem depender apenas da documentação da API.

## Stack Tecnológica

* **Backend:** Python, FastAPI, SQLAlchemy
* **Base de dados:** SQLite
* **Frontend:** HTML, Tailwind CSS, JavaScript
* **Testes:** `pytest`
* **Deploy:** Render

## Como correr localmente

1. **Clonar o repositório:**
   ```bash
   git clone [https://github.com/victorhugolmdev/url-shortener-analytics.git](https://github.com/victorhugolmdev/url-shortener-analytics.git)
   cd url-shortener-analytics