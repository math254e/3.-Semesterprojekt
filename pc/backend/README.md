# PC backend

Install [uv](https://docs.astral.sh/uv/).

On Windows:

```powershell
winget install --id=astral-sh.uv -e
```

On Linux:

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Set up environment:

```sh
uv python install 3.12
uv sync --locked
```

Sync environment:

```sh
uv sync --locked
```

Add package:

```sh
uv add <package>
```

Start the backend from the repository root:

```sh
cd pc/backend
uv run backend
```

The API runs at `http://127.0.0.1:8000`. To use the web interface, start the frontend in a second terminal as described in [the frontend README](../frontend/README.md).
