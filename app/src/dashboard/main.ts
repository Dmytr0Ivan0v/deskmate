import '../styles/fonts.css';
import '../styles/product.css';
import { mount } from 'svelte';
import Dashboard from './Dashboard.svelte';

mount(Dashboard, { target: document.getElementById('app')! });
