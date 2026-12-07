# Cereal

Run the following commands from the project root. With uv installed, create the `.venv` environment and install dependencies, then activate it in PowerShell:

```powershell
uv sync
.\.venv\Scripts\Activate.ps1
```

Once activated, your prompt shows `(.venv)`. Run `deactivate` to leave the environment. The `uv run` commands below also work without activating it first.

## Run the API

```powershell
uv run uvicorn cereal.api:app --reload
```

Open [Swagger UI](http://127.0.0.1:8000/docs) to try the API. [GET /cereal/](http://127.0.0.1:8000/cereal/) returns `{"message":"Api works"}`.

## Run the CSV importer

Start MongoDB and set `MONGODB_URI` in the same terminal. This example uses a local MongoDB instance on the default port without authentication.

```powershell
$env:MONGODB_URI = 'mongodb://localhost:27017/'
uv run cereal
```

`uv run cereal` calls `main()` in `src/cereal/__init__.py`. The importer reads `cereal.csv` from the project root, prints valid records, and inserts them into the `Cereal.cereals` collection. Each run inserts the valid records again.
