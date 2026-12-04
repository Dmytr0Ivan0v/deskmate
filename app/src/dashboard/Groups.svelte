<script lang="ts">
  import UserRoundX from '@lucide/svelte/icons/user-round-x';
  import UsersRound from '@lucide/svelte/icons/users-round';
  import type { Board } from '../lib/dashboard';
  import { fill, type Dict } from '../lib/i18n';
  import LevelTag from '../lib/LevelTag.svelte';

  let { t, board }: { t: Dict; board: Board } = $props();

  const ungrouped = $derived(board.students.filter((s) => s.group_id === null));
</script>

<ul class="groups">
  {#each board.groups as group (group.id)}
    <li class="card">
      <div class="head">
        <span class="tile"><UsersRound size={20} aria-hidden="true" /></span>
        <div>
          <h2>{group.name}</h2>
          <p class="muted">{fill(t.dashboard.members, { n: group.students })}</p>
        </div>
        {#if group.level}<LevelTag level={group.level} title={t.dashboard.stats.level} />{/if}
      </div>
      <ul class="names">
        {#each board.students.filter((s) => s.group_id === group.id) as student (student.id)}
          <li>{student.name}</li>
        {/each}
      </ul>
    </li>
  {/each}
  {#if ungrouped.length}
    <li class="card other">
      <div class="head">
        <span class="tile"><UserRoundX size={20} aria-hidden="true" /></span>
        <div>
          <h2>{t.dashboard.ungrouped}</h2>
          <p class="muted">{fill(t.dashboard.members, { n: ungrouped.length })}</p>
        </div>
      </div>
      <ul class="names">
        {#each ungrouped as student (student.id)}
          <li>{student.name}</li>
        {/each}
      </ul>
    </li>
  {/if}
</ul>

<style>
  .groups {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
    gap: 16px;
  }

  .groups > li {
    display: grid;
    align-content: start;
    gap: 14px;
    padding: 18px;
  }

  .other {
    box-shadow: none;
    border-style: dashed;
  }

  .head {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .head div {
    flex: 1;
  }

  h2 {
    font-size: 16px;
  }

  .head p {
    font-size: 13px;
  }

  .names {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }

  .names li {
    padding: 3px 10px;
    border-radius: 999px;
    background: var(--surface-2);
    font-size: 13px;
  }
</style>
