<script lang="ts">
  import Upload from '@lucide/svelte/icons/upload';
  import { ApiError } from '../lib/api';
  import { uploadTest, type Board } from '../lib/dashboard';
  import { fill, formatDate, type Dict, type Lang } from '../lib/i18n';

  let {
    t,
    lang,
    board,
    onchange,
  }: { t: Dict; lang: Lang; board: Board; onchange: (board: Board) => void } = $props();

  // the upload format, the same in every language
  const SAMPLE = `Name: Present simple
Question: She ___ to school every day.
Answer: A. go
Answer: B. goes
Answer: C. going
Correct: B`;

  const own = $derived(board.tests.filter((test) => test.own).length);
  const full = $derived(own >= board.limits.tests);

  let input = $state<HTMLInputElement>();
  let uploading = $state(false);
  let message = $state<{ text: string; error: boolean } | null>(null);

  async function upload() {
    const file = input?.files?.[0];
    if (!file || !input) return;
    // the same file can be picked again after a fix
    input.value = '';
    uploading = true;
    message = null;
    try {
      const next = await uploadTest(file);
      onchange(next);
      message = { text: fill(t.dashboard.upload.done, { name: next.tests[0]?.name ?? '' }), error: false };
    } catch (error) {
      const template = error instanceof ApiError ? t.dashboard.upload.errors[error.code] : undefined;
      message = { text: template ? fill(template, (error as ApiError).data) : t.errors.generic, error: true };
    } finally {
      uploading = false;
    }
  }
</script>

<section class="card upload">
  <div class="head">
    <span class="tile"><Upload size={20} aria-hidden="true" /></span>
    <div>
      <h2>{t.dashboard.upload.title}</h2>
      <p class="muted">{t.dashboard.upload.text}</p>
    </div>
  </div>
  <pre>{SAMPLE}</pre>
  <div class="actions">
    <button class="button primary" type="button" disabled={uploading || full} onclick={() => input?.click()}>
      <Upload size={18} aria-hidden="true" />
      {uploading ? t.dashboard.upload.uploading : t.dashboard.upload.button}
    </button>
    <input class="sr-only" type="file" accept=".txt,text/plain" tabindex="-1" bind:this={input} onchange={upload} />
    <p class="count muted">
      {fill(t.dashboard.upload.count, { n: own, max: board.limits.tests })}
      {#if full}{t.dashboard.upload.full}{/if}
    </p>
    {#if message}
      <p class:error={message.error} role="status">{message.text}</p>
    {/if}
  </div>
</section>

<div class="card table-card">
  <table class="table">
    <thead>
      <tr>
        <th>{t.dashboard.columns.test}</th>
        <th class="number">{t.dashboard.columns.questions}</th>
        <th>{t.dashboard.columns.added}</th>
      </tr>
    </thead>
    <tbody>
      {#each board.tests as test (test.id)}
        <tr>
          <td>
            {test.name}
            {#if test.current}<span class="pill">{t.dashboard.current}</span>{/if}
          </td>
          <td class="number">{test.questions}</td>
          <td class="muted">{formatDate(test.created_at, lang)}</td>
        </tr>
      {/each}
    </tbody>
  </table>
</div>

<style>
  .upload {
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

  pre {
    margin: 0;
    padding: 12px 14px;
    overflow-x: auto;
    border-radius: var(--radius-sm);
    background: var(--surface-2);
    font-size: 13px;
    line-height: 1.6;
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
</style>
