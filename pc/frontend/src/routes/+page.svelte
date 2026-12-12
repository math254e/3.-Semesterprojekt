<script lang="ts">
  import { onMount } from 'svelte';
  import { ArrowRight, ArrowUp, Grip, ImageUp, MapPin, Move, Navigation, Plus, RotateCcw, Route as RouteIcon } from '@lucide/svelte';
  import { Button } from '#lib/components/ui/button/index.js';
  type Point = [number, number];
  type Marker = { id: string; kind: 'start' | 'goal' | 'obstacle'; point: Point };
  type Drag = { id: string; x: number; y: number };
  type BackendStatus = { status: string; error: string | null };
  type TestCase = { start: Point; goal: Point; obstacles: Point[] };
  const testCases: TestCase[] = [
    { start: [2, 0], goal: [0, 4], obstacles: [[0, 3], [1, 3], [1, 1], [2, 1]] },
    { start: [2, 4], goal: [0, 4], obstacles: [[1, 1], [1, 2], [1, 3], [1, 4]] },
    { start: [1, 0], goal: [2, 3], obstacles: [[1, 1], [1, 2], [1, 3]] }
  ];
  function markersFor(testCase: TestCase): Marker[] {
    return [
      { id: 'start', kind: 'start', point: [...testCase.start] },
      { id: 'goal', kind: 'goal', point: [...testCase.goal] },
      ...testCase.obstacles.map((point, i) => ({ id: `obstacle-${i}`, kind: 'obstacle' as const, point: [...point] as Point }))
    ];
  }
  let markers = $state<Marker[]>(markersFor(testCases[0]));
  let selectedCase = $state<number | null>(0);
  let route = $state<Point[] | null>(null);
  let startDirection = $state(90);
  let directionPacket = $state(16);
  let drag = $state<Drag | null>(null);
  let board: HTMLDivElement;
  let imageInput: HTMLInputElement;
  let planning = $state(false);
  let sending = $state(false);
  let analyzing = $state(false);
  let backend = $state<BackendStatus | null>(null);
  let message = $state('');
  let visionMessage = $state('');
  let visionNotice = $state('');
  let revision = 0;
  let nextId = 4;
  let start = $derived(markers.find((m) => m.kind === 'start')!);
  let goal = $derived(markers.find((m) => m.kind === 'goal')!);
  let obstacles = $derived(markers.filter((m) => m.kind === 'obstacle'));
  let busy = $derived(planning || sending || analyzing || backend?.status === 'sending');
  let line = $derived(route?.map(([x, y]) => `${x * 100 + 50},${450 - y * 100}`).join(' ') ?? '');
  function invalidate() { revision++; route = null; message = ''; selectedCase = null; }
  function occupied(point: Point, except?: string) { return markers.some((m) => m.id !== except && m.point[0] === point[0] && m.point[1] === point[1]); }
  function position(event: PointerEvent) { const rect = board.getBoundingClientRect(); return { x: (event.clientX - rect.left) / rect.width * 100, y: (event.clientY - rect.top) / rect.height * 100 }; }
  function beginDrag(event: PointerEvent, id: string) {
    if (busy || event.button !== 0) return;
    event.preventDefault(); (event.currentTarget as HTMLElement).setPointerCapture(event.pointerId); drag = { id, ...position(event) };
  }
  function moveDrag(event: PointerEvent, id: string) { if (drag?.id === id) drag = { id, ...position(event) }; }
  function endDrag(event: PointerEvent, marker: Marker) {
    if (drag?.id !== marker.id) return;
    const { x, y } = position(event); drag = null;
    if (x < 0 || x >= 100 || y < 0 || y >= 100) {
      if (marker.kind === 'obstacle') { markers = markers.filter((m) => m.id !== marker.id); invalidate(); }
      return;
    }
    const point: Point = [Math.floor(x / (100 / 3)), 4 - Math.floor(y / 20)];
    if (occupied(point, marker.id) || (point[0] === marker.point[0] && point[1] === marker.point[1])) return;
    markers = markers.map((m) => m.id === marker.id ? { ...m, point } : m); invalidate();
  }
  function keyboardMove(event: KeyboardEvent, marker: Marker) {
    if (busy) return;
    if ((event.key === 'Delete' || event.key === 'Backspace') && marker.kind === 'obstacle') {
      event.preventDefault(); markers = markers.filter((m) => m.id !== marker.id); invalidate(); return;
    }
    const deltas: Record<string, Point> = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] };
    const delta = deltas[event.key]; if (!delta) return; event.preventDefault();
    const point: Point = [marker.point[0] + delta[0], marker.point[1] + delta[1]];
    if (point[0] < 0 || point[0] > 2 || point[1] < 0 || point[1] > 4 || occupied(point, marker.id)) return;
    markers = markers.map((m) => m.id === marker.id ? { ...m, point } : m); invalidate();
  }
  function addObstacle() {
    for (let y = 0; y < 5; y++) for (let x = 0; x < 3; x++) {
      if (!occupied([x, y])) { markers = [...markers, { id: `obstacle-${nextId++}`, kind: 'obstacle', point: [x, y] }]; invalidate(); return; }
    }
  }
  function loadCase(index: number) { markers = markersFor(testCases[index]); invalidate(); selectedCase = index; visionNotice = ''; }
  function setStartDirection(degrees: number) { startDirection = degrees; directionPacket = Math.round(degrees * Math.PI / 180 * 10); }
  function reset() { loadCase(0); setStartDirection(90); }
  async function analyzeImage(event: Event) {
    const input = event.currentTarget as HTMLInputElement;
    const image = input.files?.[0];
    input.value = '';
    if (!image || busy) return;

    analyzing = true; visionMessage = ''; const requestRevision = revision;
    try {
      const form = new FormData();
      form.append('image', image);
      const response = await fetch('/api/vision/analyze', { method: 'POST', body: form });
      const data: {
        status?: string;
        obstacles?: unknown;
        direction?: unknown;
        detail?: unknown;
        start?: Point;
        end?: Point;
      } | null = await response.json().catch(() => null);

      

      if (response.status === 404 || data?.status === 'vision_unavailable') throw new Error('Image analysis is not available yet.');
      if (!response.ok) throw new Error(typeof data?.detail === 'string' ? data.detail : 'Could not analyze the image.');
      if ((data?.status !== 'detected' && data?.status !== 'test_data') || !Array.isArray(data.obstacles)) throw new Error('The image analysis returned an invalid result.');
      if (data.direction != null && (typeof data.direction !== 'number' || !Number.isInteger(data.direction) || data.direction < 0 || data.direction > 62)) {
        throw new Error('The image analysis returned an invalid direction.');
      }

      const nextStart = data.start ?? start.point;
      const nextGoal = data.end ?? goal.point;

      const points: Point[] = [];


      for (const point of data.obstacles) {
        if (!Array.isArray(point) || point.length !== 2 || !point.every(Number.isInteger) || point[0] < 0 || point[0] > 2 || point[1] < 0 || point[1] > 4) {
          throw new Error('The image analysis returned an invalid obstacle position.');
        }
        if ([nextStart, nextGoal].some(([x, y]) => x === point[0] && y === point[1])) {
          throw new Error('An obstacle overlaps the start or destination. Move the marker and upload the image again.');
        }
        if (!points.some(([x, y]) => x === point[0] && y === point[1])) points.push([point[0], point[1]]);
      }
      if (revision !== requestRevision) throw new Error('The grid changed during analysis. Upload the image again.');
      markers = [
        { ...start, point: nextStart },
        { ...goal, point: nextGoal },
        ...points.map((point) => ({ id: `obstacle-${nextId++}`, kind: 'obstacle' as const, point }))
      ];
      if (typeof data.direction === 'number') {
        directionPacket = data.direction;
        startDirection = Math.round(data.direction * 18 / Math.PI);
      }
      invalidate();
      visionNotice = data.status === 'test_data' ? 'Showing test data. The image was not analyzed.' : '';
    } catch (error) {
      visionMessage = error instanceof Error && error.message !== 'Failed to fetch' ? error.message : 'Could not reach the backend.';
    } finally {
      analyzing = false;
    }
  }
  async function refreshStatus() {
    try { const response = await fetch('/api/status'); if (!response.ok) throw new Error(); backend = await response.json(); } catch { backend = null; }
  }
  async function planRoute() {
    planning = true; message = ''; route = null; const requestRevision = revision;
    try {
      const response = await fetch('/api/plan', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ max_x: 2, max_y: 4, start: start.point, destination: goal.point, obstacles: obstacles.map((m) => m.point) }) });
      const data = await response.json(); if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Could not plan the route.');
      if (revision === requestRevision) route = data.waypoints;
    } catch (error) { message = error instanceof Error ? error.message : 'Could not reach the backend.'; } finally { planning = false; }
  }
  async function startRoute() {
    if (!route || busy) return; sending = true; message = '';
    try {
      const response = await fetch('/api/start', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ waypoints: route, direction: directionPacket }) });
      const data = await response.json(); if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Could not start transmission.');
      await refreshStatus();
    } catch (error) { message = error instanceof Error ? error.message : 'Could not reach the backend.'; } finally { sending = false; }
  }
  onMount(() => { refreshStatus(); const timer = setInterval(refreshStatus, 2500); return () => clearInterval(timer); });
</script>

<svelte:head><title>Course planner</title><meta name="description" content="Plan a route for the robot." /></svelte:head>
<div class="app-shell min-h-screen">
  <main class="workspace">
    <div class="content-grid">
      <section class="board-card">
        <div class="card-heading">
          <h2>Course layout</h2>
          <div class="card-meta">
            <span class:online={backend} class="connection" role="status"><i></i>{backend ? 'Backend connected' : 'Backend offline'}</span>
            <div class="grid-size"><span class="tiny-grid">▦</span> 3 × 5 GRID</div>
          </div>
        </div>
        <div class="board-area"><div class="board-wrap">
          <div class="axis-y" aria-hidden="true"><span>4</span><span>3</span><span>2</span><span>1</span><span>0</span></div>
          <div class="board" bind:this={board}>
            {#each Array(15) as _, i}<div class="cell"><span>{i % 3}, {4 - Math.floor(i / 3)}</span></div>{/each}
            {#if route}<svg class="route-line" viewBox="0 0 300 500" preserveAspectRatio="none" aria-label="Planned route"><polyline points={line} /></svg>{/if}
            {#each markers as marker (marker.id)}
              <button type="button" class="marker {marker.kind}" class:dragging={drag?.id === marker.id} style:left="{drag?.id === marker.id ? drag.x : (marker.point[0] + .5) / 3 * 100}%" style:top="{drag?.id === marker.id ? drag.y : (4 - marker.point[1] + .5) / 5 * 100}%" aria-label="{marker.kind === 'goal' ? 'Destination' : marker.kind === 'start' ? 'Start' : 'Obstacle'} at {marker.point[0]}, {marker.point[1]}{marker.kind === 'start' ? `, facing ${startDirection} degrees` : ''}. Use arrow keys to move{marker.kind === 'obstacle' ? ', Delete to remove' : ''}." disabled={busy} onpointerdown={(event) => beginDrag(event, marker.id)} onpointermove={(event) => moveDrag(event, marker.id)} onpointerup={(event) => endDrag(event, marker)} onpointercancel={() => drag = null} onkeydown={(event) => keyboardMove(event, marker)}>
                {#if marker.kind === 'start'}<ArrowUp size={22} strokeWidth={3} style="transform: rotate({90 - startDirection}deg)" />{:else if marker.kind === 'goal'}<MapPin size={21} fill="currentColor" />{:else}<span class="obstacle-dot"></span>{/if}
              </button>
            {/each}
          </div>
          <div class="axis-x" aria-hidden="true"><span>0</span><span>1</span><span>2</span></div><div class="axis-label">X AXIS <ArrowRight size={12}/></div>
        </div></div>
        {#if route}
          <section class="route-detail" aria-labelledby="route-detail-title">
            <div class="route-detail-header">
              <h3 id="route-detail-title">Route sequence</h3>
              <span class="waypoint-count">{route.length} {route.length === 1 ? 'WAYPOINT' : 'WAYPOINTS'}</span>
            </div>
            <ol class="route-steps" aria-label="Planned waypoints in order">
              {#each route as point, i}
                <li>
                  {#if i > 0}<ArrowRight size={15} class="route-step-arrow" aria-hidden="true" />{/if}
                  <div class="route-step" class:first={i === 0} class:last={i === route.length - 1 && i !== 0}>
                    <span class="route-step-label">{i === 0 ? 'START' : i === route.length - 1 ? 'DESTINATION' : `WAYPOINT ${i}`}</span>
                    <span class="route-step-point">({point[0]}, {point[1]})</span>
                  </div>
                </li>
              {/each}
            </ol>
          </section>
        {/if}
        <div class="board-footer"><div><Move size={15}/><span>Drag markers to move <b>·</b> drag obstacles off the grid to remove</span></div><button type="button" onclick={reset} disabled={busy}><RotateCcw size={14}/> Reset</button></div>
      </section>
      <aside class="side-column">
        <section class="side-card"><div class="side-header"><div><h2>Course markers</h2></div><span class="header-icon"><Grip size={17}/></span></div>
          <div class="direction-control">
            <div class="direction-heading"><span id="start-direction-label">Start direction</span><span>{startDirection}°</span></div>
            <div class="direction-buttons" role="group" aria-labelledby="start-direction-label">
              {#each [0, 45, 90, 135, 180, 225, 270, 315] as direction}
                <Button variant="outline" class="direction-button {startDirection === direction ? 'active' : ''}" aria-pressed={startDirection === direction} onclick={() => setStartDirection(direction)} disabled={busy}>{direction}°</Button>
              {/each}
            </div>
          </div>
          <div class="legend-row"><span class="legend-icon start"><Navigation size={16} fill="currentColor"/></span><div><strong>Start position</strong><small>Where the robot begins</small></div><code>{start.point.join(', ')}</code></div>
          <div class="legend-row"><span class="legend-icon goal"><MapPin size={16} fill="currentColor"/></span><div><strong>Destination</strong><small>Where the robot is going</small></div><code>{goal.point.join(', ')}</code></div>
          <div class="legend-row"><span class="legend-icon obstacle"><span></span></span><div><strong>Obstacles</strong><small>Positions to avoid</small></div><code>{obstacles.length}</code></div>
          <Button variant="outline" class="add-button w-full" onclick={addObstacle} disabled={busy || markers.length === 15}><Plus size={16}/> Add obstacle</Button>
          <input bind:this={imageInput} type="file" accept="image/*" hidden onchange={analyzeImage} />
          <Button variant="outline" class="vision-button w-full" onclick={() => imageInput.click()} disabled={busy || !backend}><ImageUp size={16}/>{analyzing ? 'Analyzing image…' : 'Upload image'}</Button>
          {#if visionNotice}<p class="vision-notice" role="status">{visionNotice}</p>{/if}
          {#if visionMessage}<p class="error-message" role="alert">{visionMessage}</p>{/if}
        </section>
        <section class="side-card action-card"><div class="side-header"><div><h2>Route controls</h2></div><span class="header-icon blue"><RouteIcon size={17}/></span></div>
          <div class="route-summary"><span class="summary-icon"><RouteIcon size={17}/></span><div><strong>{route ? 'Route planned' : 'No route planned'}</strong><small>{route ? `${route.length} waypoints ready to send` : 'Plan a route to see it on the grid'}</small></div><span class:ready={route} class="summary-dot"></span></div>
          {#if message}<p class="error-message" role="alert">{message}</p>{/if}
          {#if backend?.status === 'error' && backend.error}<p class="error-message" role="alert">{backend.error}</p>{/if}
          <div class="action-buttons"><Button variant="outline" class="plan-button w-full" onclick={planRoute} disabled={busy || !backend}><RouteIcon size={16}/>{planning ? 'Planning…' : 'Plan route'}</Button><Button class="start-button w-full" onclick={startRoute} disabled={busy || !route || !backend}><Navigation size={16} fill="currentColor"/>{backend?.status === 'sending' || sending ? 'Sending…' : 'Start route'} <ArrowRight size={16} class="ml-auto"/></Button></div>
        </section>
        <section class="side-card test-cases-card" aria-labelledby="test-cases-title">
          <h2 id="test-cases-title">Test cases</h2>
          <div class="test-case-buttons">
            {#each testCases as _, i}
              <Button variant="outline" class="test-case-button {selectedCase === i ? 'active' : ''}" aria-pressed={selectedCase === i} onclick={() => loadCase(i)} disabled={busy}>Case {i + 1}</Button>
            {/each}
          </div>
        </section>
      </aside>
    </div>
  </main>
</div>
