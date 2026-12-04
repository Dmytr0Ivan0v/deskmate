<script lang="ts">
  import Check from '@lucide/svelte/icons/check';
  import FileDown from '@lucide/svelte/icons/file-down';
  import { onMount } from 'svelte';
  import { fill, type Dict, type Lang } from '../lib/i18n';
  import LevelScale from '../lib/LevelScale.svelte';
  import { ApiError } from '../lib/api';
  import { pdfUrl, sendPdf, type Result } from '../lib/mini';

  let {
    t,
    lang,
    slug,
    attempt,
    result,
    telegram,
    onagain,
    onhome,
  }: {
    t: Dict;
    lang: Lang;
    slug: string;
    attempt: number;
    result: Result;
    telegram: boolean; // the PDF goes to the chat; a download does not work in Telegram's webview
    onagain: () => void;
    onhome: () => void;
  } = $props();

  let delivery = $state<'sending' | 'sent' | 'failed'>('sending');

  async function send() {
    delivery = 'sending';
    try {
      await sendPdf(slug, attempt, lang);
      delivery = 'sent';
    } catch (error) {
      // 'sent': it went already, from this screen opened before
      delivery = error instanceof ApiError && error.code === 'sent' ? 'sent' : 'failed';
    }
  }

  onMount(() => {
    if (telegram) send();
  });
</script>

<header class="band">
  <h1 class="label">{t.result.title}</h1>
  <p class="level">{result.level}</p>
  <p class="name">{t.result.names[result.level]}</p>
</header>

<main class="under-band">
  <section class="card">
    <p class="score">{fill(t.result.right, { right: result.right, total: result.total })}</p>
    <LevelScale label={t.levels} reached={result.level} />
    {#if !telegram}
      <a class="button primary" href={pdfUrl(slug, attempt, lang)} download>
        <FileDown size={18} aria-hidden="true" />
        {t.result.pdf}
      </a>
    {:else if delivery === 'failed'}
      <div class="delivery" role="alert">
        <p class="error">{t.result.failed}</p>
        <button class="button primary" type="button" onclick={send}>{t.result.retry}</button>
      </div>
    {:else}
      <p class="delivery" class:done={delivery === 'sent'} role="status">
        {#if delivery === 'sent'}
          <Check size={18} aria-hidden="true" />
          {t.result.sent}
        {:else}
          <span class="spinner" aria-hidden="true"></span>
          {t.result.sending}
        {/if}
      </p>
    {/if}
    <button class="button secondary" type="button" onclick={onagain}>{t.result.again}</button>
  </section>
  <button class="button ghost" type="button" onclick={onhome}>{t.result.home}</button>
</main>

<style>
  .band {
    justify-items: center;
    padding-top: 32px;
    text-align: center;
  }

  .label {
    margin: 0;
    font-size: inherit;
    font-weight: 600;
  }

  .level {
    font-size: 64px;
    font-weight: 700;
    line-height: 1;
    letter-spacing: -0.03em;
    animation: pop 0.4s cubic-bezier(0.5, 1.6, 0.4, 1);
  }

  @keyframes pop {
    from {
      opacity: 0;
      transform: scale(0.6);
    }
  }

  .name {
    font-size: 17px;
    font-weight: 600;
  }

  .card {
    display: grid;
    gap: 16px;
    padding: 20px 18px;
  }

  .score {
    font-size: 17px;
    font-weight: 600;
    text-align: center;
  }

  .delivery {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: center;
    gap: 8px;
    min-height: 46px;
    padding: 0 12px;
    border-radius: 12px;
    background: var(--surface-2);
    color: var(--muted);
    font-weight: 600;
    text-align: center;
  }

  .delivery.done {
    background: var(--accent-soft);
    color: var(--accent-ink);
  }

  div.delivery {
    display: grid;
    padding: 12px;
  }

  .spinner {
    width: 16px;
    height: 16px;
    border: 2px solid currentColor;
    border-right-color: transparent;
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
  }

  @keyframes spin {
    to {
      transform: rotate(360deg);
    }
  }
</style>
