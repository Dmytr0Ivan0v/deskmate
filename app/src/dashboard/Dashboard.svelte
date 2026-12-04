<script lang="ts">
  import { ApiError } from '../lib/api';
  import { getBoard, openSandbox, type Board as Data } from '../lib/dashboard';
  import { dictFor, langFromUrl } from '../lib/i18n';
  import { paintSchool } from '../lib/schools';
  import Board from './Board.svelte';
  import Start from './Start.svelte';

  const lang = langFromUrl();
  const t = dictFor(lang);
  document.documentElement.lang = lang;

  // start: this browser has no live sandbox, the button makes one
  let status = $state<'loading' | 'start' | 'board' | 'failed'>('loading');
  let board = $state<Data | null>(null);
  let opening = $state(false);
  let refused = $state<string | null>(null);

  function show(next: Data) {
    board = next;
    paintSchool(next.school);
    status = 'board';
  }

  async function load() {
    try {
      const next = await getBoard();
      if ('start' in next) {
        paintSchool(next.start);
        status = 'start';
      } else show(next);
    } catch {
      status = 'failed';
    }
  }

  async function open() {
    opening = true;
    refused = null;
    try {
      show(await openSandbox());
    } catch (error) {
      // a refusal by the server keeps the button, so the visitor can come back to it
      if (error instanceof ApiError && error.status === 503) refused = t.dashboard.start.busy;
      else if (error instanceof ApiError && error.status === 429) refused = t.dashboard.start.often;
      else status = 'failed';
    } finally {
      opening = false;
    }
  }

  load();

  // a test taken in the student app's tab shows up on coming back to this one or to its window
  $effect(() => {
    const refresh = () => {
      if (document.visibilityState === 'visible' && status === 'board') load();
    };
    document.addEventListener('visibilitychange', refresh);
    window.addEventListener('focus', refresh);
    return () => {
      document.removeEventListener('visibilitychange', refresh);
      window.removeEventListener('focus', refresh);
    };
  });
</script>

{#if status === 'loading'}
  <p class="muted status">{t.loading}</p>
{:else if status === 'start'}
  <Start {t} {opening} {refused} onopen={open} />
{:else if status === 'board' && board}
  <Board {t} {lang} {board} onchange={show} onreload={load} />
{:else}
  <p class="error status" role="alert">{t.errors.generic}</p>
{/if}

<style>
  .status {
    padding: 24px;
  }
</style>
