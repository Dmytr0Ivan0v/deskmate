<script lang="ts">
  import ChartColumn from '@lucide/svelte/icons/chart-column';
  import FileText from '@lucide/svelte/icons/file-text';
  import GraduationCap from '@lucide/svelte/icons/graduation-cap';
  import Upload from '@lucide/svelte/icons/upload';
  import Users from '@lucide/svelte/icons/users';
  import UsersRound from '@lucide/svelte/icons/users-round';
  import { dictFor, langFromUrl } from '../lib/i18n';
  import SchoolMark from '../lib/SchoolMark.svelte';
  import { paintSchool, schoolFromUrl } from '../lib/schools';

  type Section = 'students' | 'groups' | 'results' | 'tests';
  type Stat = 'students' | 'groups' | 'taken' | 'level';

  const ICONS: Record<Section, typeof Users> = {
    students: Users,
    groups: UsersRound,
    results: ChartColumn,
    tests: FileText,
  };
  const STAT_ICONS: Record<Stat, typeof Users> = {
    students: Users,
    groups: UsersRound,
    taken: FileText,
    level: GraduationCap,
  };

  const lang = langFromUrl();
  const t = dictFor(lang);
  document.documentElement.lang = lang;
  const school = schoolFromUrl().then((s) => {
    if (s) paintSchool(s);
    return s;
  });
  const sections: Section[] = ['students', 'groups', 'results', 'tests'];
  // nothing is stored yet: a new school starts empty
  const stats: { key: Stat; value: string }[] = [
    { key: 'students', value: '0' },
    { key: 'groups', value: '0' },
    { key: 'taken', value: '0' },
    { key: 'level', value: '-' },
  ];
  let current = $state<Section>('students');
  const Empty = $derived(ICONS[current]);
</script>

{#await school}
  <p class="muted status">{t.loading}</p>
{:then school}
  {#if school}
    <div class="layout">
      <aside>
        <div class="school">
          <SchoolMark name={school.name} />
          <div>
            <p class="name">{school.name}</p>
            <p class="muted role">{t.dashboard.role}</p>
          </div>
        </div>
        <nav>
          {#each sections as section (section)}
            {@const Icon = ICONS[section]}
            <button
              type="button"
              aria-current={section === current ? 'page' : undefined}
              onclick={() => (current = section)}
            >
              <Icon size={18} aria-hidden="true" />
              {t.dashboard.sections[section].title}
            </button>
          {/each}
        </nav>
      </aside>

      <main>
        <header>
          <div>
            <p class="muted crumb">{school.name}</p>
            <h1>{t.dashboard.sections[current].title}</h1>
          </div>
          <p class="teacher">
            <span class="avatar" aria-hidden="true">{t.dashboard.role.charAt(0)}</span>
            {t.dashboard.role}
          </p>
        </header>

        <ul class="stats">
          {#each stats as stat (stat.key)}
            {@const Icon = STAT_ICONS[stat.key]}
            <li class="card">
              <span class="tile"><Icon size={20} aria-hidden="true" /></span>
              <div>
                <p class="muted label">{t.dashboard.stats[stat.key]}</p>
                <p class="value">{stat.value}</p>
              </div>
            </li>
          {/each}
        </ul>

        <section class="card empty">
          <span class="badge"><Empty size={28} aria-hidden="true" /></span>
          <h2>{t.dashboard.sections[current].empty}</h2>
          <p class="muted">{t.dashboard.sections[current].text}</p>
          {#if current === 'tests'}
            <button class="button primary" type="button">
              <Upload size={18} aria-hidden="true" />
              {t.dashboard.upload}
            </button>
          {/if}
        </section>
      </main>
    </div>
  {:else}
    <p class="muted status">{t.unknownSchool}</p>
  {/if}
{/await}

<style>
  .status {
    padding: 24px;
  }

  .layout {
    display: grid;
    grid-template-columns: 248px 1fr;
    min-height: 100vh;
  }

  aside {
    display: grid;
    align-content: start;
    gap: 24px;
    padding: 20px 14px;
    border-right: 1px solid var(--line);
    background: var(--surface);
  }

  .school {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 0 6px;
  }

  .name {
    font-weight: 600;
    line-height: 1.3;
  }

  .role {
    font-size: 13px;
  }

  nav {
    display: grid;
    gap: 4px;
  }

  nav button {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 12px;
    border: 0;
    border-radius: var(--radius-sm);
    background: none;
    color: var(--muted);
    font-weight: 600;
    text-align: left;
    cursor: pointer;
    transition:
      background 0.15s,
      color 0.15s;
  }

  nav button:hover {
    background: var(--surface-2);
    color: var(--fg);
  }

  nav button[aria-current='page'] {
    background: var(--accent-soft);
    color: var(--accent-strong);
  }

  main {
    display: grid;
    align-content: start;
    gap: 24px;
    padding: 28px 32px;
  }

  header {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }

  .crumb {
    font-size: 13px;
  }

  h1 {
    font-size: 26px;
    line-height: 1.2;
  }

  .teacher {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 4px 14px 4px 4px;
    border: 1px solid var(--line);
    border-radius: 999px;
    background: var(--surface);
    font-weight: 600;
    font-size: 14px;
  }

  .avatar {
    display: grid;
    place-items: center;
    width: 32px;
    height: 32px;
    border-radius: 50%;
    background: var(--accent);
    color: var(--on-accent);
  }

  .stats {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
  }

  .stats li {
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 16px;
  }

  .label {
    font-size: 13px;
  }

  .value {
    font-size: 24px;
    font-weight: 700;
    line-height: 1.2;
    font-variant-numeric: tabular-nums;
  }

  .empty {
    display: grid;
    justify-items: center;
    gap: 10px;
    padding: 56px 24px;
    text-align: center;
  }

  .empty p {
    max-width: 44ch;
  }

  .badge {
    display: grid;
    place-items: center;
    width: 72px;
    height: 72px;
    margin-bottom: 6px;
    border-radius: 50%;
    background: var(--accent-soft);
    box-shadow: 0 0 0 10px color-mix(in srgb, var(--accent) 5%, white);
    color: var(--accent-strong);
  }

  h2 {
    font-size: 18px;
  }

  .empty .button {
    margin-top: 8px;
  }

  @media (max-width: 1000px) {
    .stats {
      grid-template-columns: repeat(2, 1fr);
    }
  }

  /* the browser window on a phone: the menu goes on top as a row of tabs */
  @media (max-width: 720px) {
    .layout {
      grid-template-columns: 1fr;
      grid-template-rows: auto 1fr;
    }

    aside {
      gap: 14px;
      padding: 14px;
      border-right: 0;
      border-bottom: 1px solid var(--line);
    }

    nav {
      grid-auto-flow: column;
      overflow-x: auto;
      scrollbar-width: none;
    }

    /* four tabs fit in 400 px without the icons */
    nav button {
      padding: 8px 12px;
      white-space: nowrap;
    }

    nav button :global(svg) {
      display: none;
    }

    main {
      gap: 16px;
      padding: 20px 16px;
    }

    .teacher,
    .crumb {
      display: none;
    }

    .stats {
      gap: 10px;
    }

    .stats li {
      gap: 10px;
      padding: 12px;
    }

    .stats .tile {
      width: 36px;
      height: 36px;
    }

    .value {
      font-size: 20px;
    }

    .empty {
      padding: 40px 20px;
    }
  }
</style>
