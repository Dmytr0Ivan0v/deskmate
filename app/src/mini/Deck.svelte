<script lang="ts">
  import ArrowLeft from '@lucide/svelte/icons/arrow-left';
  import Check from '@lucide/svelte/icons/check';
  import RotateCcw from '@lucide/svelte/icons/rotate-ccw';
  import Volume2 from '@lucide/svelte/icons/volume-2';
  import { fill, type Dict } from '../lib/i18n';
  import LevelTag from '../lib/LevelTag.svelte';
  import { getDeck, type Card } from '../lib/mini';

  let { t, slug, deck: id, onexit }: { t: Dict; slug: string; deck: number; onexit: () => void } = $props();

  // what a student knows stays here, in the app: nothing about it goes to the server
  let cards = $state<Card[]>([]);
  let round = $state<Card[]>([]);
  let index = $state(0);
  let flipped = $state(false);
  let learning = $state<Card[]>([]);
  // once, when the screen opens
  const loaded = (async () => {
    const deck = await getDeck(slug, id);
    cards = deck.cards;
    start(deck.cards);
    return deck;
  })();

  const card = $derived(round[index]);
  const finished = $derived(round.length > 0 && index >= round.length);
  // the browser's own voice reads the teacher's cards, which have no mp3
  const canSpeak = 'speechSynthesis' in window;

  function start(next: Card[]) {
    round = next;
    index = 0;
    flipped = false;
    learning = [];
  }

  function answer(known: boolean) {
    if (!known && card) learning.push(card);
    flipped = false;
    index += 1;
  }

  function listen(card: Card) {
    if (card.audio) {
      void new Audio(`/audio/${card.audio}`).play();
      return;
    }
    speechSynthesis.cancel();
    const words = new SpeechSynthesisUtterance(card.term);
    words.lang = 'en-GB';
    speechSynthesis.speak(words);
  }
</script>

{#await loaded}
  <p class="muted status">{t.loading}</p>
{:then deck}
  <div class="screen">
    <header>
      <button class="exit" type="button" aria-label={t.mini.cards.exit} title={t.mini.cards.exit} onclick={onexit}>
        <ArrowLeft size={20} aria-hidden="true" />
      </button>
      <p class="title">{deck.name}</p>
      {#if deck.level}<LevelTag level={deck.level} />{/if}
    </header>
    <ol class="progress" aria-hidden="true">
      {#each round as item, i (item.id)}
        <li class:done={i < index} class:here={i === index}></li>
      {/each}
    </ol>

    <main>
      {#if finished}
        <section class="card summary">
          <span class="badge"><Check size={28} aria-hidden="true" /></span>
          <h2>{fill(t.mini.cards.done, { known: round.length - learning.length, total: round.length })}</h2>
          {#if learning.length}
            <button class="button primary" type="button" onclick={() => start([...learning])}>
              {fill(t.mini.cards.repeat, { n: learning.length })}
            </button>
          {/if}
          <button class="button secondary" type="button" onclick={() => start(cards)}>
            <RotateCcw size={18} aria-hidden="true" />
            {t.mini.cards.again}
          </button>
          <button class="button ghost" type="button" onclick={onexit}>{t.mini.cards.decks}</button>
        </section>
      {:else if card}
        <p class="muted count">{fill(t.mini.cards.card, { n: index + 1, total: round.length })}</p>
        {#key card.id}
          <button
            class="flip"
            class:flipped
            type="button"
            aria-label={t.mini.cards.turn}
            aria-pressed={flipped}
            onclick={() => (flipped = !flipped)}
          >
            <span class="side front" aria-hidden={flipped}>
              <span class="term">{card.term}</span>
            </span>
            <span class="side back" aria-hidden={!flipped}>
              <span class="term small">{card.term}</span>
              <span class="meaning">{card.meaning}</span>
              {#if card.translation}<span class="translation">{card.translation}</span>{/if}
            </span>
          </button>
        {/key}
        {#if card.audio || canSpeak}
          <div class="sound">
            <button class="button secondary" type="button" onclick={() => listen(card)}>
              <Volume2 size={18} aria-hidden="true" />
              {t.mini.cards.listen}
            </button>
            {#if card.audio}<p class="muted">{t.mini.cards.aiVoice}</p>{/if}
          </div>
        {/if}
      {/if}
    </main>

    {#if !finished && card}
      <footer>
        {#if flipped}
          <button class="button secondary" type="button" onclick={() => answer(false)}>{t.mini.cards.learn}</button>
          <button class="button primary" type="button" onclick={() => answer(true)}>{t.mini.cards.know}</button>
        {:else}
          <button class="button primary wide" type="button" onclick={() => (flipped = true)}>
            {t.mini.cards.flip}
          </button>
        {/if}
      </footer>
    {/if}
  </div>
{:catch}
  <div class="status">
    <p class="error" role="alert">{t.errors.generic}</p>
    <button class="button secondary" type="button" onclick={onexit}>{t.mini.cards.decks}</button>
  </div>
{/await}

<style>
  .screen {
    display: flex;
    flex-direction: column;
    min-height: 100dvh;
  }

  .status {
    display: grid;
    gap: 16px;
    padding: 24px 16px;
  }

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

  .title {
    flex: 1;
    font-weight: 600;
  }

  /* one step per card: seen ones in the school's colour, the current one marked */
  .progress {
    display: flex;
    gap: 3px;
    padding: 12px 16px 0;
  }

  .progress li {
    flex: 1;
    height: 6px;
    border-radius: 999px;
    background: var(--line);
  }

  .progress li.done {
    background: var(--accent);
  }

  .progress li.here {
    box-shadow:
      0 0 0 2px var(--surface),
      0 0 0 3px var(--accent);
  }

  main {
    display: grid;
    align-content: start;
    gap: 14px;
    padding: 20px 16px;
  }

  .count {
    font-size: 14px;
    text-align: center;
  }

  /* both sides in one grid cell; the card turns around its vertical axis */
  .flip {
    display: grid;
    min-height: 240px;
    padding: 0;
    border: 0;
    background: none;
    color: var(--fg);
    cursor: pointer;
    perspective: 1200px;
  }

  .side {
    grid-area: 1 / 1;
    display: grid;
    align-content: center;
    justify-items: center;
    gap: 10px;
    padding: 28px 22px;
    border: 1px solid var(--line);
    border-radius: var(--radius);
    background: var(--surface);
    box-shadow: var(--shadow);
    text-align: center;
    backface-visibility: hidden;
    transition: transform 0.4s;
  }

  .back {
    background: linear-gradient(160deg, var(--surface), var(--accent-soft));
    transform: rotateY(180deg);
  }

  .flipped .front {
    transform: rotateY(-180deg);
  }

  .flipped .back {
    transform: rotateY(0deg);
  }

  .term {
    font-size: 30px;
    font-weight: 700;
    letter-spacing: -0.02em;
  }

  .term.small {
    font-size: 15px;
    color: var(--accent-ink);
  }

  .meaning {
    font-size: 19px;
    font-weight: 600;
    line-height: 1.35;
  }

  .translation {
    color: var(--muted);
    font-size: 16px;
  }

  .sound {
    display: grid;
    justify-items: center;
    gap: 6px;
  }

  .sound p {
    font-size: 12px;
  }

  .summary {
    display: grid;
    justify-items: center;
    gap: 12px;
    padding: 28px 20px;
    text-align: center;
  }

  .summary .button {
    width: 100%;
  }

  .badge {
    display: grid;
    place-items: center;
    width: 64px;
    height: 64px;
    border-radius: 50%;
    background: var(--accent-soft);
    color: var(--accent-ink);
  }

  h2 {
    font-size: 20px;
  }

  footer {
    position: sticky;
    bottom: 0;
    margin-top: auto;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    padding: 12px 16px calc(12px + env(safe-area-inset-bottom, 0px));
    border-top: 1px solid var(--line);
    background: color-mix(in srgb, var(--bg) 90%, transparent);
    backdrop-filter: blur(8px);
  }

  .wide {
    grid-column: 1 / -1;
  }
</style>
