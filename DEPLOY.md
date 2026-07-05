# DEPLOY — IC Sensing

Target default: **Render** (Frankfurt), Web Service Flask — igual às restantes ferramentas Buinho.

## Render

1. Criar repo `ic-sensing` em `Buinho-Creative-Hub` e fazer push deste código
2. Render → New Web Service → ligar ao repo, branch `main`, region **Frankfurt**
3. Build Command: `pip install -r requirements.txt` (nunca listar packages literalmente)
4. Start Command: `gunicorn app:app`
5. Auto-deploy: ON (push no GitHub = deploy)
6. Env var opcional: `IC_DB_PATH=/var/data/ic_sensing.db` + **Persistent Disk** montado em `/var/data` (sem disco, o SQLite reinicia a cada deploy — só aceitável em demo)
7. CNAME sugerido: `sensing.buinho.eu` (subdomínio inédito → sem limpeza DNS necessária)

## Notas

- `app` é exportado ao nível do módulo (requisito Render, senão 502)
- Plan: Free chega para piloto; Pro se os nós enviarem 24/7 em produção (cold starts perdem leituras? não — os nós repetem a cada 30 s, mas o primeiro POST após idle falha por timeout; Pro elimina isto)
- Seed inicial em produção: definir env var `IC_ADMIN_TOKEN` (valor forte) e usar o endpoint
  remoto — `curl -X POST .../api/v1/admin/rooms -H "Authorization: Bearer $IC_ADMIN_TOKEN" -d '{"name":"Sala X","floor":"Piso 0"}'`
  devolve o token do nó. (Alternativa com shell: `python manage.py add-room ...`)
