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
ALLOWED_ORIGINS=http://localhost:5173
```

Generate a signing secret with `uv run python -c 'import secrets; print(secrets.token_urlsafe(32))'`. Keep `.env` out of Git and reuse the same secret across restarts. On HTTPS deployments, omit `SESSION_HTTPS_ONLY` or set it to `true` so the cookie is sent only over HTTPS.

Set `ALLOWED_ORIGINS` to your frontend's exact origin, including the port. Separate multiple origins with commas. Run the same command in fish or PowerShell.

```sh
uv run --env-file .env -- uvicorn cereal.api:app --reload
```

Open [Swagger UI](http://127.0.0.1:8000/docs) to see the request schemas and try each endpoint.

## API endpoints

### Accounts

| Endpoint | What it does |
| --- | --- |
| `POST /account/create` | Accepts `user_name`, `email`, and `password` as JSON. Creates the account and logs you in. Returns `401` if the email is already registered. |
| `POST /account/login` | Checks the supplied JSON `email` and `password`. Returns `401` for invalid credentials. |
| `POST /account/logout` | Clears the session and returns `{"logged_out": true}`. Takes no request body. |

Account creation requires at least eight password characters, including an uppercase letter, a lowercase letter, a digit, and a symbol. Successful creation and login both return `{"logged_in": true}` and set a signed session cookie with a one-hour lifetime.

### Cereals

Anyone can read cereals. To add, update, or remove one, first create an account or log in and send the session cookie with the request. Swagger UI handles the cookie in the same browser session. Requests without a valid session return `401` on these write endpoints.

| Endpoint | What it does |
| --- | --- |
| `GET /cereal/all` | Lists all cereals matching the optional filters. Returns an empty list when nothing matches. |
| `GET /cereal/{id}` | Returns one cereal by its MongoDB ID. Returns `404` if the cereal is missing. |
| `GET /cereal/{id}/image` | Returns the JPEG or PNG bytes. Returns `404` if the cereal or image is missing and `400` if the stored image fails validation. |
| `POST /cereal/add` | Accepts a full cereal record as JSON. With an `id`, updates the matching cereal and returns it, or returns `null` if the ID is unknown. Without an `id`, creates a cereal or returns the existing record with the same `mfr` and `name`. |
| `DELETE /cereal/remove` | Deletes one cereal. Send a JSON body containing either `id` alone or both `name` and `mfr`. Returns `{"deleted": true}` on success or `404` if nothing matched. |

Cereal JSON responses omit image data. Use the returned `_id` string as the `id` in a request body or URL. Invalid IDs, filters, and request bodies return `422`.

#### Filter cereals

Use `filters=field:operator:value` and repeat `filters` to require every condition to match. For example, [this query](http://127.0.0.1:8000/cereal/all?filters=mfr:eq:K&filters=calories:lte:100) finds cereals from manufacturer `K` with at most 100 calories.

```http
GET /cereal/all?filters=mfr:eq:K&filters=calories:lte:100
```

Supported operators are `eq` (equal), `ne` (unequal), `lt` (less than), `lte` (at most), `gt` (greater than), and `gte` (at least).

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

`uv run cereal` calls `main()` in `src/cereal/__init__.py`. The importer also runs at API startup. It reads `cereal.csv` from the project root and inserts valid records into `Cereal.cereals`, skipping existing manufacturer and name pairs.

## Run the unit tests

From the project root, run the same command in fish or PowerShell.

```sh
uv run python -m unittest discover -s tests -v
```

The unit tests use Python's built-in `unittest`. The `add_cereal()` test mocks the MongoDB client, so the suite runs without a MongoDB server or a configured `MONGODB_URI`.
