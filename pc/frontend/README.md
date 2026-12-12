# Course planner frontend

From the repository root, start the backend in one terminal:

```sh
cd pc/backend
uv run backend
```

In a second terminal, also starting from the repository root, install the frontend dependencies and start the development server:

```sh
cd pc/frontend
npm.cmd install
npm.cmd run dev
```

If PowerShell blocks `npm.ps1`, run these commands from `pc/frontend`:

```powershell
npm.cmd install
npm.cmd run dev
```

Open the address printed by Vite. The development server proxies `/api` requests to the backend on `127.0.0.1:8000`.

If the backend's `.venv` fails with an access error on Windows, use a separate environment in the backend terminal:

```powershell
$env:UV_PROJECT_ENVIRONMENT = "$env:LOCALAPPDATA\semester-project-backend-venv"
$env:UV_LINK_MODE = "copy"
uv sync
uv run backend
```

These environment variables last for the current terminal session.

Drag the markers to change the course, add obstacles with the button, and drag obstacles off the grid to remove them. Focus a marker and use the arrow keys to move it; Delete removes a focused obstacle. Plan a route before starting transmission. The connection indicator describes the PC backend, not the robot.
