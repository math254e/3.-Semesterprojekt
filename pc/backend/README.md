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

Running the program:

```sh
uv run backend
```