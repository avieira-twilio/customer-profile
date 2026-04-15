import { writable } from 'svelte/store';

export const user = writable<{ email: string; name: string } | null>(null);
export const authReady = writable(false);
