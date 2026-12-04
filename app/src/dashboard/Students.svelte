<script lang="ts">
  import { moveStudent, type Board, type Result, type Student } from '../lib/dashboard';
  import { fill, formatDate, type Dict, type Lang } from '../lib/i18n';
  import LevelTag from '../lib/LevelTag.svelte';

  let {
    t,
    lang,
    board,
    onchange,
    onreload,
  }: { t: Dict; lang: Lang; board: Board; onchange: (board: Board) => void; onreload: () => void } = $props();

  // results come newest first, so the first one of a student is their latest
  const latest = $derived.by(() => {
    const found = new Map<number, Result>();
    for (const result of board.results) if (!found.has(result.student_id)) found.set(result.student_id, result);
    return found;
  });
  let moving = $state<number | null>(null);

  async function move(student: Student, value: string) {
    moving = student.id;
    try {
      onchange(await moveStudent(student.id, value ? Number(value) : null));
    } catch {
      // the select shows what the server has
      onreload();
    } finally {
      moving = null;
    }
  }
</script>

<div class="card table-card">
  <table class="table">
    <thead>
      <tr>
        <th>{t.dashboard.columns.name}</th>
        <th>{t.dashboard.columns.group}</th>
        <th>{t.dashboard.columns.level}</th>
        <th>{t.dashboard.columns.date}</th>
      </tr>
    </thead>
    <tbody>
      {#each board.students as student (student.id)}
        {@const result = latest.get(student.id)}
        <tr>
          <td>
            {student.name}
            {#if student.you}<span class="pill">{t.dashboard.you}</span>{/if}
          </td>
          <td>
            <select
              aria-label={fill(t.dashboard.groupOf, { name: student.name })}
              value={student.group_id ?? ''}
              disabled={moving === student.id}
              onchange={(event) => move(student, event.currentTarget.value)}
            >
              <option value="">{t.dashboard.noGroup}</option>
              {#each board.groups as group (group.id)}
                <option value={group.id}>{group.name}</option>
              {/each}
            </select>
          </td>
          <td>
            {#if result}
              <LevelTag level={result.level} />
            {:else}
              <span class="muted">{t.dashboard.notTaken}</span>
            {/if}
          </td>
          <td class="muted">{result ? formatDate(result.finished_at, lang) : ''}</td>
        </tr>
      {/each}
    </tbody>
  </table>
</div>

<style>
  select {
    min-width: 150px;
    padding: 6px 28px 6px 10px;
    border: 1px solid var(--line);
    border-radius: 8px;
    background: var(--surface);
    color: var(--fg);
    font: inherit;
    font-size: 14px;
    cursor: pointer;
  }

  select:hover:enabled {
    border-color: color-mix(in srgb, var(--accent) 40%, var(--line));
  }
</style>
