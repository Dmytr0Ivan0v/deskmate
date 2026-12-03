<script lang="ts">
  import ArrowRight from '@lucide/svelte/icons/arrow-right';
  import ClipboardCheck from '@lucide/svelte/icons/clipboard-check';
  import Layers from '@lucide/svelte/icons/layers';
  import Volume2 from '@lucide/svelte/icons/volume-2';
  import { dictFor, langFromUrl } from '../lib/i18n';
  import { LEVELS } from '../lib/levels';
  import SchoolMark from '../lib/SchoolMark.svelte';
  import { paintSchool, schoolFromUrl } from '../lib/schools';

  const lang = langFromUrl();
  const t = dictFor(lang);
  document.documentElement.lang = lang;
  const school = schoolFromUrl().then((s) => {
    if (s) paintSchool(s);
    return s;
  });
</script>

<div class="app">
  {#await school}
    <p class="muted status">{t.loading}</p>
  {:then school}
    {#if school}
      <header>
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

      <main>
        <section class="card">
          <div class="head">
            <span class="tile"><ClipboardCheck size={22} aria-hidden="true" /></span>
            <div>
              <h2>{t.mini.test.title}</h2>
              <p class="muted">{t.mini.test.text}</p>
            </div>
          </div>
          <ul class="facts">
            {#each t.mini.test.facts as fact (fact)}
              <li>{fact}</li>
            {/each}
          </ul>
          <ol class="scale" aria-label={t.levels}>
            {#each LEVELS as level (level)}
              <li>{level}</li>
            {/each}
          </ol>
          <button class="button primary" type="button">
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
          <button class="button secondary" type="button">{t.mini.cards.open}</button>
        </section>
      </main>
    {:else}
      <p class="muted status">{t.unknownSchool}</p>
    {/if}
  {/await}
</div>

<style>
  /* full width inside Telegram and the phone window; a phone-wide column in a desktop tab */
  .app {
    max-width: 480px;
    margin: 0 auto;
  }

  .status {
    padding: 24px 16px;
  }

  header {
    position: relative;
    overflow: hidden;
    display: grid;
    gap: 8px;
    padding: 20px 20px 64px;
    border-radius: 0 0 28px 28px;
    background:
      radial-gradient(circle at 100% 0%, rgba(255, 255, 255, 0.22) 0 72px, transparent 73px),
      radial-gradient(circle at 88% 100%, rgba(255, 255, 255, 0.1) 0 96px, transparent 97px),
      linear-gradient(140deg, var(--accent), var(--accent-strong));
    color: var(--on-accent);
  }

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

  main {
    position: relative;
    display: grid;
    gap: 14px;
    margin-top: -44px;
    padding: 0 16px 24px;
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

  /* the levels from A1 up, each a shade deeper */
  .scale {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 6px;
    font-size: 12px;
    font-weight: 600;
    color: var(--muted);
    text-align: center;
  }

  .scale li {
    display: grid;
    gap: 6px;
  }

  .scale li::before {
    content: '';
    height: 8px;
    border-radius: 999px;
    background: color-mix(in srgb, var(--accent) 20%, var(--surface-2));
  }

  .scale li:nth-child(2)::before {
    background: color-mix(in srgb, var(--accent) 40%, var(--surface-2));
  }

  .scale li:nth-child(3)::before {
    background: color-mix(in srgb, var(--accent) 60%, var(--surface-2));
  }

  .scale li:nth-child(4)::before {
    background: color-mix(in srgb, var(--accent) 80%, var(--surface-2));
  }

  .scale li:nth-child(5)::before {
    background: var(--accent);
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
    color: var(--accent-strong);
  }

  .button {
    width: 100%;
  }
</style>
