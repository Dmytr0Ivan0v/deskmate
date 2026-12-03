import '../styles/fonts.css';
import '../styles/product.css';
import { mount } from 'svelte';
import Mini from './Mini.svelte';

mount(Mini, { target: document.getElementById('app')! });
