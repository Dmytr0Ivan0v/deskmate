<script lang="ts">
  import LayoutDashboard from '@lucide/svelte/icons/layout-dashboard';
  import type { Dict } from '../lib/i18n';

  let {
    t,
    opening,
    refused,
    onopen,
  }: { t: Dict; opening: boolean; refused: string | null; onopen: () => void } = $props();
</script>

<main>
  <section class="card">
    <span class="badge"><LayoutDashboard size={30} aria-hidden="true" /></span>
    <h1>{t.dashboard.start.title}</h1>
    <p class="muted">{t.dashboard.start.text}</p>
    <button class="button primary" type="button" disabled={opening} onclick={onopen}>
      {t.dashboard.start.open}
    </button>
    {#if refused}
      <p class="error" role="alert">{refused}</p>
    {/if}
    <p class="muted note">{t.dashboard.start.note}</p>
  </section>
</main>

<style>
  main {
    display: grid;
    place-items: center;
    min-height: 100vh;
    padding: 24px 16px;
  }

  section {
    display: grid;
    justify-items: center;
    gap: 12px;
    max-width: 480px;
    padding: 40px 32px;
    text-align: center;
  }

  .badge {
    display: grid;
    place-items: center;
    width: 76px;
    height: 76px;
    margin-bottom: 6px;
    border-radius: 50%;
    background: var(--accent-soft);
    box-shadow: 0 0 0 10px color-mix(in srgb, var(--accent) 5%, white);
    color: var(--accent-ink);
  }

  h1 {
    font-size: 24px;
  }

  .button {
    margin-top: 8px;
    min-width: 220px;
  }

  .note {
    font-size: 13px;
  }
</style>
