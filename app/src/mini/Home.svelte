<script lang="ts">
  import ArrowRight from '@lucide/svelte/icons/arrow-right';
  import ClipboardCheck from '@lucide/svelte/icons/clipboard-check';
  import Layers from '@lucide/svelte/icons/layers';
  import Volume2 from '@lucide/svelte/icons/volume-2';
  import { fill, type Dict } from '../lib/i18n';
  import LevelScale from '../lib/LevelScale.svelte';
  import SchoolMark from '../lib/SchoolMark.svelte';
  import type { School } from '../lib/schools';

  let {
    t,
    school,
    questions,
    onstart,
    ondecks,
  }: { t: Dict; school: School; questions: number; onstart: () => void; ondecks: () => void } = $props();
</script>

<header class="band">
  <div class="who">
    <SchoolMark name={school.name} light />
    <div>
      <p class="name">{school.name}</p>
      <p class="role">{t.mini.role}</p>
    </div>
  </div>
  <h1>{t.mini.title}</h1>
  <p class="lead">{t.mini.lead}</p>
</header>

<main class="under-band">
  <section class="card">
    <div class="head">
      <span class="tile"><ClipboardCheck size={22} aria-hidden="true" /></span>
      <div>
        <h2>{t.mini.test.title}</h2>
        <p class="muted">{t.mini.test.text}</p>
      </div>
    </div>
    <ul class="facts">
      <li>{fill(t.mini.test.questions, { n: questions })}</li>
      {#each t.mini.test.facts as fact (fact)}
        <li>{fact}</li>
      {/each}
    </ul>
    <LevelScale label={t.levels} />
    <button class="button primary" type="button" onclick={onstart}>
      {t.mini.test.start}
      <ArrowRight size={18} aria-hidden="true" />
    </button>
  </section>

  <section class="card">
    <div class="head">
      <span class="tile"><Layers size={22} aria-hidden="true" /></span>
      <div>
        <h2>{t.mini.cards.title}</h2>
        <p class="muted">{t.mini.cards.text}</p>
      </div>
    </div>
    <div class="deck" aria-hidden="true">
      <div class="flashcard">
        <div>
          <p class="word">{t.mini.cards.word}</p>
          <p class="muted">{t.mini.cards.meaning}</p>
        </div>
        <span class="sound"><Volume2 size={18} /></span>
      </div>
    </div>
    <button class="button secondary" type="button" onclick={ondecks}>{t.mini.cards.open}</button>
  </section>
</main>

<style>
  .who {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 16px;
  }

  .name {
    font-weight: 600;
    line-height: 1.3;
  }

  .role {
    font-size: 13px;
  }

  h1 {
    font-size: 26px;
    line-height: 1.2;
  }

  .lead {
    max-width: 40ch;
  }

  .card {
    display: grid;
    gap: 16px;
    padding: 18px;
  }

  .head {
    display: flex;
    gap: 14px;
  }

  h2 {
    font-size: 17px;
    line-height: 1.3;
  }

  .head p {
    font-size: 14px;
  }

  .facts {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }

  .facts li {
    padding: 4px 10px;
    border-radius: 999px;
    background: var(--surface-2);
    font-size: 13px;
    font-weight: 600;
  }

  /* a card on top of a short stack */
  .deck {
    position: relative;
    padding: 0 10px 12px;
  }

  .deck::before,
  .deck::after {
    content: '';
    position: absolute;
    inset: 12px 22px 0;
    border-radius: 14px;
    background: var(--accent-soft-2);
  }

  .deck::before {
    inset: 6px 16px 6px;
    background: var(--accent-soft);
    border: 1px solid var(--line);
    z-index: 1;
  }

  .flashcard {
    position: relative;
    z-index: 2;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 16px 18px;
    border: 1px solid var(--line);
    border-radius: 14px;
    background: var(--surface);
    box-shadow: var(--shadow);
  }

  .word {
    font-size: 20px;
    font-weight: 700;
    letter-spacing: -0.01em;
  }

  .flashcard .muted {
    font-size: 14px;
  }

  .sound {
    display: grid;
    place-items: center;
    flex: none;
    width: 36px;
    height: 36px;
    border-radius: 50%;
    background: var(--accent-soft);
    color: var(--accent-ink);
  }

  .button {
    width: 100%;
  }
</style>
