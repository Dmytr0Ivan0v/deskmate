<script lang="ts">
  import Layers from '@lucide/svelte/icons/layers';
  import Plus from '@lucide/svelte/icons/plus';
  import { ApiError } from '../lib/api';
  import { addDeck, type Board } from '../lib/dashboard';
  import { fill, formatDate, type Dict, type Lang } from '../lib/i18n';
  import LevelTag from '../lib/LevelTag.svelte';

  let {
    t,
    lang,
    board,
    onchange,
  }: { t: Dict; lang: Lang; board: Board; onchange: (board: Board) => void } = $props();

  const PLACEHOLDER = 'bread - хліб\ncheese - сир\nwell-known - відомий';

  const own = $derived(board.decks.filter((deck) => deck.level === null).length);
  const full = $derived(own >= board.limits.decks);

  let name = $state('');
  let text = $state('');
  let adding = $state(false);
  let message = $state<{ text: string; error: boolean } | null>(null);

  async function add(event: SubmitEvent) {
    event.preventDefault();
    adding = true;
    message = null;
    try {
      onchange(await addDeck(name, text));
      message = { text: fill(t.dashboard.decks.done, { name: name.trim() }), error: false };
      name = '';
      text = '';
    } catch (error) {
      const template = error instanceof ApiError ? t.dashboard.decks.errors[error.code] : undefined;
      message = { text: template ? fill(template, (error as ApiError).data) : t.errors.generic, error: true };
    } finally {
      adding = false;
    }
  }
</script>

<form class="card add" onsubmit={add}>
  <div class="head">
    <span class="tile"><Layers size={20} aria-hidden="true" /></span>
    <div>
      <h2>{t.dashboard.decks.title}</h2>
      <p class="muted">{t.dashboard.decks.text}</p>
    </div>
  </div>
  <label>
    <span>{t.dashboard.decks.name}</span>
    <input type="text" maxlength="80" required bind:value={name} />
  </label>
  <label>
    <span>{t.dashboard.decks.cards}</span>
    <textarea rows="5" required placeholder={PLACEHOLDER} bind:value={text}></textarea>
  </label>
  <div class="actions">
    <button class="button primary" type="submit" disabled={adding || full}>
      <Plus size={18} aria-hidden="true" />
      {adding ? t.dashboard.decks.adding : t.dashboard.decks.button}
    </button>
    <p class="count muted">
      {fill(t.dashboard.decks.count, { n: own, max: board.limits.decks })}
      {#if full}{t.dashboard.decks.full}{/if}
    </p>
    {#if message}
      <p class:error={message.error} role="status">{message.text}</p>
    {/if}
  </div>
</form>

<div class="card table-card">
  <table class="table">
    <thead>
      <tr>
        <th>{t.dashboard.columns.deck}</th>
        <th class="number">{t.dashboard.columns.cards}</th>
        <th>{t.dashboard.columns.added}</th>
      </tr>
    </thead>
    <tbody>
      {#each board.decks as deck (deck.id)}
        <tr>
          <td>
            {deck.name}
            {#if deck.level}
              <LevelTag level={deck.level} title={t.dashboard.decks.ready} />
            {:else}
              <span class="pill">{t.dashboard.decks.own}</span>
            {/if}
          </td>
          <td class="number">{deck.cards}</td>
          <td class="muted">{formatDate(deck.created_at, lang)}</td>
        </tr>
      {/each}
    </tbody>
  </table>
</div>

<style>
  .add {
    display: grid;
    gap: 14px;
    padding: 18px;
  }

  .head {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  h2 {
    font-size: 16px;
  }

  .head p {
    font-size: 14px;
  }

  label {
    display: grid;
    gap: 6px;
    font-size: 14px;
    font-weight: 600;
  }

  input,
  textarea {
    width: 100%;
    padding: 10px 12px;
    border: 1px solid var(--line);
    border-radius: var(--radius-sm);
    background: var(--surface);
    color: var(--fg);
    font: inherit;
    font-weight: 400;
  }

  textarea {
    resize: vertical;
    font-size: 14px;
    line-height: 1.6;
  }

  input:focus-visible,
  textarea:focus-visible {
    outline: 2px solid var(--accent);
    outline-offset: 0;
    border-color: transparent;
  }

  .actions {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 12px;
  }

  .actions p {
    font-size: 14px;
    font-weight: 600;
  }

  .actions p:not(.error, .count) {
    color: var(--accent-ink);
  }

  .actions .count {
    font-weight: 400;
  }

  td :global(.tag) {
    margin-left: 6px;
  }
</style>
