# Jupyter Notebook

Interface web para execução de código Python no servidor, com suporte a múltiplas células e estado persistente entre execuções.

---

## Como executar

**Pré-requisitos:** Docker e Docker Compose.

```bash
cd tp-jupyter
docker compose up -d
```

Acesse: `http://localhost:6543`

Para parar: `docker compose down`

---

## Estrutura

```
tp-jupyter/
├── Dockerfile
├── docker-compose.yml
├── app/
│   ├── app.py              # backend Flask
│   ├── requirements.txt
│   └── templates/
│       └── index.html      # frontend
├── nginx/                  # proxy reverso (melhoria futura)
├── prometheus/             # métricas (melhoria futura)
└── grafana/                # dashboards (melhoria futura)
```

### Frontend
- Células de código criadas dinamicamente via JavaScript
- Editor CodeMirror (syntax highlighting, atalhos, indentação automática)
- `Ctrl+Enter` para executar, botão `Reset kernel` para limpar o estado
- Comunicação com o backend via `fetch` + JSON

### Backend
- Flask com Gunicorn, **1 worker** (intencional pois garante namespace compartilhado)
- `GET /` — serve a interface
- `POST /execute` — recebe `{"code": "..."}`, executa, retorna `{"output": "...", "error": bool}`
- `POST /reset` — limpa o namespace do servidor

### Execução
- `exec(code, _namespace)` em um dicionário global — variáveis persistem entre células
- `stdout`/`stderr` capturados com `io.StringIO` e devolvidos como string
- Execução em thread separada com timeout de 30s — previne travamento por loops infinitos

---

## Decisões

- **Flask:** Framework que já uso no dia a dia; simples, sem overhead, suficiente para a demanda.

- **Docker:** Garante ambiente reproduzível sem depender do sistema do host e facilita evoluir para múltiplos serviços quando necessário.

- **Gunicorn com 1 worker:** com múltiplos workers, cada processo teria seu próprio `_namespace` e o estado seria perdido entre células. Worker único garante que o mesmo dicionário é compartilhado em toda a sessão.

- **Namespace global:** Garantir que variáveis definidas numa célula ficam disponíveis nas seguintes.

- **Thread com timeout:** Abandona a execução e reseta o estado sem derrubar o servidor caso trave algum processo.

- **Nginx + Prometheus + Grafana preparados:** Deixei a infraestrutura pronta e comentada no `docker-compose.yml` (necessário alguns ajustes)

- **Usuário não-root no container:** `exec()` roda código arbitrário. Limitar permissões do usuário.

---

## Limitações

- `exec()` sem sandbox: o código tem acesso ao sistema de arquivos, rede e subprocessos do container.
- Namespace compartilhado: múltiplos usuários simultâneos interferem no estado um do outro.
- Worker único: execuções concorrentes ficam enfileiradas.
- Sem persistência: reiniciar o container perde células e variáveis.
- Sem autenticação: qualquer pessoa com acesso à porta consegue executar código.

---

## O que não foi implementado

- **Autenticação:** a config de HTTP Basic Auth no Nginx já está preparada para quando fizer sentido.
- **Isolamento por sessão:** exigiria namespace por usuário e gerenciamento de estado.
- **Persistência:** não foi solicitado e falta de tempo.
- **Validação de entrada:** necessário quando tiver exposição pública.

---

## Melhorias

### Segurança
- **Sandbox:** isolar o `exec()` — impede acesso ao sistema de arquivos e rede do host.
- **Autenticação:** HTTP Basic Auth ou token via Nginx.
- **Rate limiting:** limitar requisições por IP no Nginx.

### Escalabilidade
- **Fila assíncrona:** Celery + Redis para processar execuções sem bloqueio, permitindo múltiplos workers.
- **Namespace por sessão:** isolamento via cookie/token para suportar múltiplos usuários.

### Performance
- **Workers paralelos:** viável após implementar sandbox por subprocesso — remove a limitação do worker único.

### Observabilidade
- **Prometheus + Grafana:** métricas de execução (tempo, erros, req/s).
- **Logs estruturados:** registrar execuções em JSON com timestamp, duração e status.

### UX
- **Persistência local:** salvar células no `localStorage` para não perder o trabalho ao recarregar a página.

---

## Uso de IA

O projeto foi estruturado com auxílio do Claude Sonnet 4.6 (Anthropic).

Ponto de partida: imagens Docker já configuradas, frontend inicial funcional e definição do fluxo desejado (células com namespace persistente, timeout, reset de kernel). A IA foi usada para analisar a estrutura, opinar sobre decisões de implementação (worker único, thread vs subprocesso) e refinar o código final.
