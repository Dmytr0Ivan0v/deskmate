<script lang="ts">
  import ChartColumn from '@lucide/svelte/icons/chart-column';
  import Clock from '@lucide/svelte/icons/clock';
  import ExternalLink from '@lucide/svelte/icons/external-link';
  import FileText from '@lucide/svelte/icons/file-text';
  import GraduationCap from '@lucide/svelte/icons/graduation-cap';
  import Layers from '@lucide/svelte/icons/layers';
  import Smartphone from '@lucide/svelte/icons/smartphone';
  import Users from '@lucide/svelte/icons/users';
  import UsersRound from '@lucide/svelte/icons/users-round';
  import { studentAppUrl, type Board } from '../lib/dashboard';
  import { fill, type Dict, type Lang } from '../lib/i18n';
  import SchoolMark from '../lib/SchoolMark.svelte';
  import Decks from './Decks.svelte';
  import Groups from './Groups.svelte';
  import Results from './Results.svelte';
  import Students from './Students.svelte';
  import Tests from './Tests.svelte';

  let {
    t,
    lang,
    board,
    onchange,
    onreload,
  }: { t: Dict; lang: Lang; board: Board; onchange: (board: Board) => void; onreload: () => void } = $props();

  type Section = 'students' | 'groups' | 'results' | 'tests' | 'decks';
  const sections: Section[] = ['students', 'groups', 'results', 'tests', 'decks'];
  const ICONS: Record<Section, typeof Users> = {
    students: Users,
    groups: UsersRound,
    results: ChartColumn,
    tests: FileText,
    decks: Layers,
  };
  let current = $state<Section>('students');

  const stats = $derived([
    { label: t.dashboard.stats.students, value: String(board.stats.students), icon: Users },
    { label: t.dashboard.stats.groups, value: String(board.stats.groups), icon: UsersRound },
    { label: t.dashboard.stats.taken, value: String(board.stats.taken), icon: FileText },
    { label: t.dashboard.stats.level, value: board.stats.level ?? '-', icon: GraduationCap },
  ]);

  // minutes until the sandbox is deleted; at 0 the page asks again and gets the start screen
  let now = $state(Date.now());
  const left = $derived(Math.max(0, Math.ceil((Date.parse(board.school.expires_at) - now) / 60000)));
  $effect(() => {
    const timer = setInterval(() => (now = Date.now()), 15000);
    return () => clearInterval(timer);
  });
  $effect(() => {
    if (left === 0) onreload();
  });
</script>

<div class="layout">
  <aside>
    <div class="school">
      <SchoolMark name={board.school.name} light />
      <div>
        <p class="name">{board.school.name}</p>
        <p class="role">{t.dashboard.role}</p>
      </div>
    </div>
    <nav>
      {#each sections as section (section)}
        {@const Icon = ICONS[section]}
        <button
          type="button"
          aria-current={section === current ? 'page' : undefined}
          onclick={(event) => {
            current = section;
            // on a phone the tabs scroll sideways: keep the chosen one in sight
            event.currentTarget.scrollIntoView({ block: 'nearest', inline: 'nearest' });
          }}
        >
          <Icon size={18} aria-hidden="true" />
          {t.dashboard.sections[section]}
        </button>
      {/each}
    </nav>
  </aside>

  <main>
    <header>
      <div>
        <p class="muted crumb">{board.school.name}</p>
        <h1>{t.dashboard.sections[current]}</h1>
      </div>
      <p class="left">
        <Clock size={16} aria-hidden="true" />
        {fill(t.dashboard.left, { n: left })}
      </p>
    </header>

    <ul class="stats">
      {#each stats as stat (stat.label)}
        <li class="card">
          <span class="tile"><stat.icon size={20} aria-hidden="true" /></span>
          <div>
            <p class="muted label">{stat.label}</p>
            <p class="value">{stat.value}</p>
          </div>
        </li>
      {/each}
    </ul>

    <section class="card student-app">
      <span class="tile"><Smartphone size={20} aria-hidden="true" /></span>
      <div>
        <h2>{t.dashboard.studentApp.title}</h2>
        <p class="muted">{t.dashboard.studentApp.text}</p>
      </div>
      <a class="button secondary" href={studentAppUrl(board.school.slug, lang)} target="_blank" rel="noopener">
        {t.dashboard.studentApp.open}
        <ExternalLink size={16} aria-hidden="true" />
      </a>
    </section>

    {#if current === 'students'}
      <Students {t} {lang} {board} {onchange} {onreload} />
    {:else if current === 'groups'}
      <Groups {t} {board} />
    {:else if current === 'results'}
      <Results {t} {lang} {board} />
    {:else if current === 'tests'}
      <Tests {t} {lang} {board} {onchange} />
    {:else}
      <Decks {t} {lang} {board} {onchange} />
    {/if}
  </main>
</div>

<style>
  .layout {
    display: grid;
    grid-template-columns: 248px 1fr;
    min-height: 100vh;
  }

  /* dark, in a deep shade of the school's colour: white holds 14:1 on it, the dimmed menu 7.9:1 */
  aside {
    display: grid;
    align-content: start;
    gap: 24px;
    padding: 20px 14px;
    background: color-mix(in oklab, var(--accent) 34%, #0b0f17);
    color: #ffffff;
  }

  aside :focus-visible {
    outline-color: #ffffff;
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
    color: rgba(255, 255, 255, 0.72);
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
    color: rgba(255, 255, 255, 0.72);
    font-weight: 600;
    text-align: left;
    cursor: pointer;
    transition:
      background 0.15s,
      color 0.15s;
  }

  nav button:hover {
    background: rgba(255, 255, 255, 0.08);
    color: #ffffff;
  }

  nav button[aria-current='page'] {
    background: rgba(255, 255, 255, 0.16);
    color: #ffffff;
  }

  main {
    display: grid;
    align-content: start;
    gap: 20px;
    min-width: 0;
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

  .left {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 6px 14px;
    border: 1px solid var(--line);
    border-radius: 999px;
    background: var(--surface);
    color: var(--muted);
    font-size: 14px;
    font-weight: 600;
    font-variant-numeric: tabular-nums;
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

  .student-app {
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 16px;
    background: var(--accent-soft);
    border-color: transparent;
    box-shadow: none;
  }

  .student-app .tile,
  .student-app .button {
    background: var(--surface);
  }

  .student-app div {
    flex: 1;
  }

  h2 {
    font-size: 16px;
  }

  .student-app p {
    font-size: 14px;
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
    }

    nav {
      grid-auto-flow: column;
      overflow-x: auto;
      scrollbar-width: none;
    }

    /* without the icons; the row scrolls sideways when the tabs are wider than the phone */
    nav button {
      padding: 8px 10px;
      font-size: 14px;
      white-space: nowrap;
    }

    nav button :global(svg) {
      display: none;
    }

    main {
      gap: 16px;
      padding: 20px 16px;
    }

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

    .student-app {
      flex-wrap: wrap;
    }

    .student-app div {
      flex-basis: calc(100% - 58px);
    }

    .student-app .button {
      width: 100%;
    }
  }
</style>
