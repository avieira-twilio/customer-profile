<script lang="ts">
  import '../app.css';
  import { user, authReady } from '$lib/stores';

  let { children, data } = $props();

  $effect(() => {
    if (data?.me?.email) {
      user.set(data.me);
    } else {
      user.set(null);
    }
    authReady.set(true);
  });
</script>

{@render children()}
