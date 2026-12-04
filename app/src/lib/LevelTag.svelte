<script lang="ts">
  import { LEVELS } from './levels';

  // a level in a table or a card; a higher level is a deeper shade of the school's colour
  let { level, title }: { level: string; title?: string } = $props();
  const step = $derived(LEVELS.indexOf(level));
</script>

<span class="tag" class:s1={step === 1} class:s2={step === 2} class:s3={step === 3} class:s4={step === 4} {title}>
  {level}
</span>

<style>
  .tag {
    display: inline-grid;
    place-items: center;
    min-width: 40px;
    padding: 2px 8px;
    border-radius: 999px;
    background: color-mix(in srgb, var(--accent) 9%, var(--surface));
    color: var(--accent-ink);
    font-size: 13px;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
  }

  .s1 {
    background: color-mix(in srgb, var(--accent) 13%, var(--surface));
  }

  .s2 {
    background: color-mix(in srgb, var(--accent) 18%, var(--surface));
  }

  /* the two highest are filled; white holds 4.5:1 on both */
  .s3 {
    background: var(--accent);
    color: var(--on-accent);
  }

  .s4 {
    background: var(--accent-strong);
    color: var(--on-accent);
  }
</style>
