<script lang="ts">
  // light: a white mark for a coloured background
  let { name, light = false }: { name: string; light?: boolean } = $props();
</script>

<span class="mark" class:light aria-hidden="true">{name.charAt(0)}</span>

<style>
  .mark {
    display: grid;
    place-items: center;
    flex: none;
    width: 40px;
    height: 40px;
    border-radius: 12px;
    background: var(--accent);
    color: var(--on-accent);
    font-size: 18px;
    font-weight: 700;
    box-shadow: var(--shadow-accent);
  }

  /* on the coloured band: white in any theme */
  .light {
    background: #ffffff;
    color: var(--accent-strong);
    box-shadow: 0 6px 16px -6px rgba(0, 0, 0, 0.35);
  }
</style>
