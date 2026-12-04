<script lang="ts">
  import { dictFor, langFromUrl } from '../lib/i18n';
  import { ApiError } from '../lib/api';
  import { openApp, type Result as Outcome } from '../lib/mini';
  import { paintSchool } from '../lib/schools';
  import { startTelegram } from '../lib/telegram';
  import Deck from './Deck.svelte';
  import Decks from './Decks.svelte';
  import Home from './Home.svelte';
  import Result from './Result.svelte';
  import Test from './Test.svelte';

  startTelegram();
  const lang = langFromUrl();
  const t = dictFor(lang);
  document.documentElement.lang = lang;
  const slug = new URLSearchParams(location.search).get('school') ?? '';
  const opened = openApp(slug).then((o) => {
    paintSchool(o.school);
    return o;
  });

  let screen = $state<'home' | 'test' | 'result' | 'decks' | 'deck'>('home');
  let deck = $state(0);
  let attempt = $state(0);
  let result = $state<Outcome | null>(null);

  function show(next: typeof screen) {
    screen = next;
    scrollTo(0, 0);
  }
</script>

<div class="app">
  {#await opened}
    <p class="muted status">{t.loading}</p>
  {:then { school, telegram, questions }}
    {#if screen === 'home'}
      <Home {t} {school} {questions} onstart={() => show('test')} ondecks={() => show('decks')} />
    {:else if screen === 'decks'}
      <Decks
        {t}
        {slug}
        onexit={() => show('home')}
        onopen={(id) => {
          deck = id;
          show('deck');
        }}
      />
    {:else if screen === 'deck'}
      <Deck {t} {slug} {deck} onexit={() => show('decks')} />
    {:else if screen === 'test'}
      <Test
        {t}
        {slug}
        onexit={() => show('home')}
        onfinish={(id, outcome) => {
          attempt = id;
          result = outcome;
          show('result');
        }}
      />
    {:else if result}
      <Result
        {t}
        {lang}
        {slug}
        {attempt}
        {result}
        {telegram}
        onagain={() => show('test')}
        onhome={() => show('home')}
      />
    {/if}
  {:catch failure}
    <p class="error status" role="alert">
      {failure instanceof ApiError && failure.code === 'school' ? t.unknownSchool : t.errors.generic}
    </p>
  {/await}
</div>

<style>
  /* full width inside Telegram and the phone window; a phone-wide column in a desktop tab */
  .app {
    max-width: 480px;
    min-height: 100vh;
    margin: 0 auto;
  }

  .status {
    padding: 24px 16px;
  }
</style>
