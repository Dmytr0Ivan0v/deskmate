<script lang="ts">
  import FileDown from '@lucide/svelte/icons/file-down';
  import { pdfUrl, type Board } from '../lib/dashboard';
  import { fill, formatDate, type Dict, type Lang } from '../lib/i18n';
  import LevelTag from '../lib/LevelTag.svelte';

  let { t, lang, board }: { t: Dict; lang: Lang; board: Board } = $props();

  const students = $derived(new Map(board.students.map((s) => [s.id, s])));
  const tests = $derived(new Map(board.tests.map((test) => [test.id, test.name])));
</script>

<div class="card table-card">
  <table class="table">
    <thead>
      <tr>
        <th>{t.dashboard.columns.student}</th>
        <th>{t.dashboard.columns.test}</th>
        <th class="number">{t.dashboard.columns.score}</th>
        <th>{t.dashboard.columns.level}</th>
        <th>{t.dashboard.columns.date}</th>
        <th><span class="sr-only">PDF</span></th>
      </tr>
    </thead>
    <tbody>
      {#each board.results as result (result.id)}
        {@const student = students.get(result.student_id)}
        <tr>
          <td>
            {student?.name}
            {#if student?.you}<span class="pill">{t.dashboard.you}</span>{/if}
          </td>
          <td>{tests.get(result.test_id)}</td>
          <td class="number">{result.right} / {result.total}</td>
          <td><LevelTag level={result.level} /></td>
          <td class="muted">{formatDate(result.finished_at, lang)}</td>
          <td>
            <a
              class="pdf"
              href={pdfUrl(result.id, lang)}
              download
              aria-label={fill(t.dashboard.pdf, { name: student?.name ?? '' })}
            >
              <FileDown size={18} aria-hidden="true" />
            </a>
          </td>
        </tr>
      {/each}
    </tbody>
  </table>
</div>

<style>
  .pdf {
    display: inline-grid;
    place-items: center;
    width: 32px;
    height: 32px;
    border-radius: 8px;
    color: var(--accent-ink);
  }

  .pdf:hover {
    background: var(--accent-soft);
  }
</style>
