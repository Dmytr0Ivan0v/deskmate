<script lang="ts">
  import { LEVELS } from './levels';

  // without reached: the whole scale, each step a shade deeper; with it: the steps up to the level
  let { label, reached }: { label: string; reached?: string } = $props();
  const index = $derived(reached ? LEVELS.indexOf(reached) : LEVELS.length - 1);
</script>

<ol class="scale" class:result={reached !== undefined} aria-label={label}>
  {#each LEVELS as level, i (level)}
    <li class:off={i > index} class:current={reached === level} aria-current={reached === level ? 'step' : undefined}>
      {level}
    </li>
  {/each}
</ol>

<style>
  .scale {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 6px;
    margin: 0;
    padding: 0;
    list-style: none;
    font-size: 12px;
    font-weight: 600;
    color: var(--muted);
    text-align: center;
  }

  li {
    display: grid;
    gap: 6px;
  }

  li::before {
    content: '';
    height: 8px;
    border-radius: 999px;
    background: color-mix(in srgb, var(--accent) 20%, var(--surface-2));
  }

  li:nth-child(2)::before {
    background: color-mix(in srgb, var(--accent) 40%, var(--surface-2));
  }

  li:nth-child(3)::before {
    background: color-mix(in srgb, var(--accent) 60%, var(--surface-2));
  }

  li:nth-child(4)::before {
    background: color-mix(in srgb, var(--accent) 80%, var(--surface-2));
  }

  li:nth-child(5)::before {
    background: var(--accent);
  }

  li.off::before {
    background: var(--surface-2);
  }

  .result li::before {
    height: 10px;
  }

  li.current {
    color: var(--accent-strong);
  }
</style>
