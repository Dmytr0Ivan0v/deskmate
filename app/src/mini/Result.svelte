<script lang="ts">
  import FileDown from '@lucide/svelte/icons/file-down';
  import { fill, type Dict, type Lang } from '../lib/i18n';
  import LevelScale from '../lib/LevelScale.svelte';
  import { pdfUrl, type Result } from '../lib/mini';

  let {
    t,
    lang,
    slug,
    attempt,
    result,
    onagain,
    onhome,
  }: {
    t: Dict;
    lang: Lang;
    slug: string;
    attempt: number;
    result: Result;
    onagain: () => void;
    onhome: () => void;
  } = $props();
</script>

<header class="band">
  <p class="label">{t.result.title}</p>
  <p class="level">{result.level}</p>
  <p class="name">{t.result.names[result.level]}</p>
</header>

<main class="under-band">
  <section class="card">
    <p class="score">{fill(t.result.right, { right: result.right, total: result.total })}</p>
    <LevelScale label={t.levels} reached={result.level} />
    <a class="button primary" href={pdfUrl(slug, attempt, lang)} download>
      <FileDown size={18} aria-hidden="true" />
      {t.result.pdf}
    </a>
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
</style>
