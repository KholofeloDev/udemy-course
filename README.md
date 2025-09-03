# Odoo Technical training - Introduction to Odoo Development.

This is a guide on how to get started on the odoo system:


## Steps to how to get started:

1. Make Sure Your Project Structure Looks Like This:

````bash
odoo-dev/
│── docker-compose.yml
│── Dockerfile
│── odoo.conf
│── addons/                # your custom modules
│   └── payroll_ticket/
│── pgdata/                # Postgres data

````

2. How to Run Odoo in Docker:

```bash
docker compose up -d
```

Check logs:

```bash
docker compose logs -f web
```

Stop containers:
```
docker compose down
```

3. Update Your Module

When you edit code in VS Code (Python/XML/CSV files), the container sees it instantly because of the bind mount (./addons:/mnt/extra-addons).

To apply changes, restart the server or update the module:

```bash
# Restart Odoo service
docker compose restart web
```

```bash
# OR run an update command
docker compose exec web odoo --db_host=db --db_port=5432 --db_user=odoo --db_password='<DB_PASSWORD>' -d Testing -u estate --stop-after-init
```

4. Connect your Postgres datababase:

```bash
docker compose exec -it db psql -U odoo -d postgres
```

```bash
docker compose exec -it db psql -U odoo -d <name_of_ui_database> 
```




