<script lang="ts">
  import ArrowLeft from '@lucide/svelte/icons/arrow-left';
  import ArrowRight from '@lucide/svelte/icons/arrow-right';
  import X from '@lucide/svelte/icons/x';
  import { fill, type Dict } from '../lib/i18n';
  import { ApiError } from '../lib/api';
  import { answer, finish, getTest, startAttempt, type Result } from '../lib/mini';

  let {
    t,
    slug,
    onfinish,
    onexit,
  }: { t: Dict; slug: string; onfinish: (attempt: number, result: Result) => void; onexit: () => void } = $props();

  // a new attempt each time the screen opens
  const ready = (async () => {
    const test = await getTest(slug);
    return { test, attempt: await startAttempt(slug, test.id) };
  })();

  let index = $state(0);
  let choices = $state<Record<number, string>>({});
  let busy = $state(false);
  let error = $state('');

  async function choose(attempt: number, question: number, key: string, last: boolean) {
    const before = choices[question];
    const at = index;
    choices[question] = key;
    error = '';
    try {
      await answer(slug, attempt, question, key);
    } catch {
      if (before === undefined) delete choices[question];
      else choices[question] = before;
      error = t.errors.generic;
      return;
    }
    // on to the next question, unless the student has moved already
    if (!last) setTimeout(() => index === at && (index = at + 1), 250);
  }

  async function done(attempt: number) {
    busy = true;
    error = '';
    try {
      onfinish(attempt, await finish(slug, attempt));
    } catch {
      error = t.errors.generic;
    }
    busy = false;
  }
</script>

{#await ready}
  <p class="muted status">{t.loading}</p>
{:then { test, attempt }}
  {@const total = test.questions.length}
  {@const question = test.questions[index]!}
  {@const last = index === total - 1}
  <div class="screen">
    <header>
      <button class="exit" type="button" aria-label={t.test.exit} title={t.test.exit} onclick={onexit}>
        <X size={20} aria-hidden="true" />
      </button>
      <p class="count">{fill(t.test.question, { n: index + 1, total })}</p>
    </header>
    <ol class="progress" aria-hidden="true">
      {#each test.questions as item, i (item.id)}
        <li class:done={choices[item.id] !== undefined} class:here={i === index}></li>
      {/each}
    </ol>

    <main>
      {#key question.id}
        <fieldset class="card">
          <legend>{question.text}</legend>
          {#each Object.entries(question.options) as [key, text] (key)}
            <label class="option" class:chosen={choices[question.id] === key}>
              <input
                type="radio"
                name="choice"
                value={key}
                checked={choices[question.id] === key}
                onchange={() => choose(attempt, question.id, key, last)}
              />
              <span class="key" aria-hidden="true">{key}</span>
              <span>{text}</span>
            </label>
          {/each}
        </fieldset>
      {/key}
      {#if error}
        <p class="error" role="alert">{error}</p>
      {/if}
    </main>

    <footer>
      <button class="button secondary" type="button" disabled={index === 0} onclick={() => (index -= 1)}>
        <ArrowLeft size={18} aria-hidden="true" />
        {t.test.back}
      </button>
      {#if last}
        <button
          class="button primary"
          type="button"
          disabled={busy || Object.keys(choices).length < total}
          onclick={() => done(attempt)}
        >
          {t.test.finish}
        </button>
      {:else}
        <button
          class="button primary"
          type="button"
          disabled={choices[question.id] === undefined}
          onclick={() => (index += 1)}
        >
          {t.test.next}
          <ArrowRight size={18} aria-hidden="true" />
        </button>
      {/if}
    </footer>
  </div>
{:catch failure}
  <div class="status">
    <p class="error" role="alert">
      {failure instanceof ApiError && failure.code === 'test' ? t.errors.noTest : t.errors.generic}
    </p>
    <button class="button secondary" type="button" onclick={onexit}>{t.result.home}</button>
  </div>
{/await}

<style>
  .status {
    display: grid;
    gap: 16px;
    padding: 24px 16px;
  }

  /* the buttons stay at the bottom of the screen, under the thumb */
  .screen {
    display: flex;
    flex-direction: column;
    min-height: 100dvh;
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

  .count {
    font-weight: 600;
  }

  /* one step per question: answered ones in the school's colour, the current one marked */
  .progress {
    display: flex;
    gap: 4px;
    padding: 12px 16px 0;
  }

  .progress li {
    flex: 1;
    height: 6px;
    border-radius: 999px;
    background: var(--line);
    transition: background 0.2s;
  }

  .progress li.done {
    background: var(--accent);
  }

  .progress li.here {
    box-shadow: 0 0 0 2px var(--surface), 0 0 0 3px var(--accent);
  }

  main {
    display: grid;
    gap: 12px;
    padding: 20px 16px;
  }

  fieldset {
    display: grid;
    gap: 10px;
    margin: 0;
    padding: 20px 16px 16px;
    animation: enter 0.25s ease-out;
  }

  @keyframes enter {
    from {
      opacity: 0;
      transform: translateX(12px);
    }
  }

  legend {
    float: left;
    width: 100%;
    margin-bottom: 8px;
    padding: 0;
    font-size: 19px;
    font-weight: 600;
    line-height: 1.4;
    white-space: pre-line;
  }

  .option {
    position: relative;
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px 14px;
    border: 1px solid var(--line);
    border-radius: 12px;
    background: var(--surface);
    cursor: pointer;
    transition:
      border-color 0.15s,
      background 0.15s;
  }

  .option:hover {
    border-color: color-mix(in srgb, var(--accent) 45%, var(--line));
  }

  .option.chosen {
    border-color: var(--accent);
    background: var(--accent-soft);
  }

  /* the radio stays for the keyboard and screen readers; the letter shows the state */
  input {
    position: absolute;
    opacity: 0;
    pointer-events: none;
  }

  .option:has(input:focus-visible) {
    outline: 2px solid var(--accent);
    outline-offset: 2px;
  }

  .key {
    display: grid;
    place-items: center;
    flex: none;
    width: 30px;
    height: 30px;
    border-radius: 8px;
    background: var(--surface-2);
    color: var(--muted);
    font-size: 14px;
    font-weight: 700;
  }

  .chosen .key {
    background: var(--accent);
    color: var(--on-accent);
  }

  footer {
    position: sticky;
    bottom: 0;
    margin-top: auto;
    display: grid;
    grid-template-columns: 1fr 1.6fr;
    gap: 10px;
    padding: 12px 16px calc(12px + env(safe-area-inset-bottom, 0px));
    border-top: 1px solid var(--line);
    background: color-mix(in srgb, var(--bg) 90%, transparent);
    backdrop-filter: blur(8px);
  }
</style>
