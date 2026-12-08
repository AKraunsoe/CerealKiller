# Cereal

Run the following commands from the project root. With uv installed, run `uv sync` to create the `.venv` environment and install dependencies, then activate it using your shell.

**PowerShell (Windows)**

```powershell
uv sync
.\.venv\Scripts\Activate.ps1
```

**fish (Linux or macOS)**

```fish
uv sync
source .venv/bin/activate.fish
```

Once activated, your prompt shows `(.venv)`. Run `deactivate` to leave the environment. The `uv run` commands below also work without activating it first.

## Run the API

Start MongoDB, then configure a `.env` file in the project root. For local development over HTTP, use these settings and replace the placeholder with a random signing secret.

```dotenv
MONGODB_URI=mongodb://localhost:27017/
SESSION_SECRET=replace_with_a_random_secret
SESSION_HTTPS_ONLY=false
```

Generate a signing secret with `uv run python -c 'import secrets; print(secrets.token_urlsafe(32))'`. Keep `.env` out of Git and reuse the same secret across restarts. On HTTPS deployments, omit `SESSION_HTTPS_ONLY` or set it to `true` so the cookie is sent only over HTTPS.

Run the same command in fish or PowerShell.

```sh
uv run --env-file .env -- uvicorn cereal.api:app --reload
```

Open [Swagger UI](http://127.0.0.1:8000/docs) to try the API. `GET /cereal/cereals` lists cereals. `POST /account/login` accepts an existing account's email and password and sets a signed session cookie on success.

## Run the CSV importer

Start MongoDB and set `MONGODB_URI` in the same terminal. This example uses a local MongoDB instance on the default port without authentication.

**PowerShell**

```powershell
$env:MONGODB_URI = 'mongodb://localhost:27017/'
uv run cereal
```

**fish**

```fish
set -gx MONGODB_URI 'mongodb://localhost:27017/'
uv run cereal
```

`uv run cereal` calls `main()` in `src/cereal/__init__.py`. The importer reads `cereal.csv` from the project root, prints valid records, and inserts them into the `Cereal.cereals` collection. Each run inserts the valid records again.

## Run the unit tests

From the project root, run the same command in fish or PowerShell.

```sh
uv run python -m unittest discover -s tests -v
```

The unit tests use Python's built-in `unittest`. The `add_cereal()` test mocks the MongoDB client, so the suite runs without a MongoDB server or a configured `MONGODB_URI`.
