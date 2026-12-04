<script lang="ts">
  import ArrowLeft from '@lucide/svelte/icons/arrow-left';
  import ChevronRight from '@lucide/svelte/icons/chevron-right';
  import Layers from '@lucide/svelte/icons/layers';
  import { fill, type Dict } from '../lib/i18n';
  import LevelTag from '../lib/LevelTag.svelte';
  import { getDecks } from '../lib/mini';

  let {
    t,
    slug,
    onopen,
    onexit,
  }: { t: Dict; slug: string; onopen: (deck: number) => void; onexit: () => void } = $props();

  // once, when the screen opens
  const decks = (async () => getDecks(slug))();
</script>

<header>
  <button class="exit" type="button" aria-label={t.mini.cards.exit} title={t.mini.cards.exit} onclick={onexit}>
    <ArrowLeft size={20} aria-hidden="true" />
  </button>
  <h1>{t.mini.cards.title}</h1>
</header>

<main>
  {#await decks}
    <p class="muted">{t.loading}</p>
  {:then decks}
    <ul>
      {#each decks as deck (deck.id)}
        <li>
          <button class="card" type="button" onclick={() => onopen(deck.id)}>
            <span class="tile"><Layers size={20} aria-hidden="true" /></span>
            <span class="text">
              <span class="name">{deck.name}</span>
              <span class="muted">
                {deck.level ? '' : `${t.mini.cards.own} · `}{fill(t.mini.cards.count, { n: deck.cards })}
              </span>
            </span>
            {#if deck.level}<LevelTag level={deck.level} />{/if}
            <ChevronRight size={18} aria-hidden="true" />
          </button>
        </li>
      {/each}
    </ul>
  {:catch}
    <p class="error" role="alert">{t.errors.generic}</p>
  {/await}
</main>

<style>
  header {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 12px 16px 0;
  }

  .exit {
    display: grid;
    place-items: center;
    width: 40px;
    height: 40px;
    margin-left: -8px;
    border: 0;
    border-radius: 50%;
    background: none;
    color: var(--muted);
    cursor: pointer;
  }

  .exit:hover {
    background: var(--surface-2);
    color: var(--fg);
  }

  h1 {
    font-size: 20px;
  }

  main {
    padding: 16px 16px 24px;
  }

  ul {
    display: grid;
    gap: 10px;
  }

  .card {
    display: flex;
    align-items: center;
    gap: 14px;
    width: 100%;
    padding: 14px 16px;
    color: var(--fg);
    text-align: left;
    cursor: pointer;
    transition: border-color 0.15s;
  }

  .card:hover {
    border-color: color-mix(in srgb, var(--accent) 40%, var(--line));
  }

  .card > :global(svg) {
    flex: none;
    color: var(--muted);
  }

  .text {
    display: grid;
    flex: 1;
  }

  .name {
    font-weight: 600;
  }

  .text .muted {
    font-size: 13px;
  }
</style>
