<script lang="ts">
  import { createEventDispatcher, onMount } from 'svelte';
  const dispatch = createEventDispatcher();

  interface Breed { id: number; name: string }
  let breeds: Breed[] = [];
  let name = '';
  let breedId = '';
  let age: string = '';
  let gender: string = 'Male';
  let description = '';
  let submitting = false;
  let error: string | null = null;
  let success = false;

  const reset = () => {
    name = '';
    breedId = '';
    age = '';
    gender = 'Male';
    description = '';
  };

  const loadBreeds = async () => {
    try {
      const res = await fetch('/api/breeds');
      if (res.ok) breeds = await res.json();
    } catch (_) {}
  };

  onMount(loadBreeds);

  const handleSubmit = async (e: SubmitEvent) => {
    e.preventDefault();
    error = null;
    success = false;
    submitting = true;
    try {
      const payload: Record<string, any> = {
        name: name.trim(),
        breed_id: breedId,
        gender,
      };
      if (age) payload.age = parseInt(age, 10);
      if (description.trim()) payload.description = description.trim();

      const res = await fetch('/api/dogs', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      if (res.ok || res.status === 201) {
        const created = await res.json();
        success = true;
        dispatch('created', created);
        reset();
      } else {
        const json = await res.json().catch(() => ({}));
        error = json.error || `Failed: ${res.status}`;
      }
    } catch (err) {
      error = err instanceof Error ? err.message : String(err);
    } finally {
      submitting = false;
    }
  };
</script>

<div class="bg-slate-800/60 rounded-xl border border-slate-700 p-6 backdrop-blur-sm mb-8">
  <h3 class="text-xl font-semibold text-slate-100 mb-4">Add New Dog</h3>
  <form on:submit|preventDefault={handleSubmit} class="space-y-4">
    <div>
      <label class="block text-sm text-slate-400 mb-1" for="dog-name">Name</label>
      <input id="dog-name" bind:value={name} required class="w-full bg-slate-900 border border-slate-700 rounded px-3 py-2 text-slate-100 focus:outline-none focus:ring-1 focus:ring-blue-500" />
    </div>
    <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
      <div>
        <label class="block text-sm text-slate-400 mb-1" for="dog-breed">Breed</label>
        <select id="dog-breed" bind:value={breedId} required class="w-full bg-slate-900 border border-slate-700 rounded px-3 py-2 text-slate-100 focus:outline-none focus:ring-1 focus:ring-blue-500">
          <option value='' disabled selected>Select breed</option>
          {#each breeds as b}
            <option value={b.id}>{b.name}</option>
          {/each}
        </select>
      </div>
      <div>
        <label class="block text-sm text-slate-400 mb-1" for="dog-age">Age</label>
        <input id="dog-age" type="number" min="0" max="20" bind:value={age} class="w-full bg-slate-900 border border-slate-700 rounded px-3 py-2 text-slate-100 focus:outline-none focus:ring-1 focus:ring-blue-500" />
      </div>
      <div>
        <label class="block text-sm text-slate-400 mb-1" for="dog-gender">Gender</label>
        <select id="dog-gender" bind:value={gender} class="w-full bg-slate-900 border border-slate-700 rounded px-3 py-2 text-slate-100 focus:outline-none focus:ring-1 focus:ring-blue-500">
          <option>Male</option>
          <option>Female</option>
          <option>Unknown</option>
        </select>
      </div>
    </div>
    <div>
      <label class="block text-sm text-slate-400 mb-1" for="dog-description">Description</label>
      <textarea id="dog-description" bind:value={description} rows={3} class="w-full bg-slate-900 border border-slate-700 rounded px-3 py-2 text-slate-100 focus:outline-none focus:ring-1 focus:ring-blue-500" placeholder="Brief description (min 10 chars if provided)"></textarea>
    </div>
    {#if error}
      <div class="text-sm text-red-400">{error}</div>
    {/if}
    {#if success}
      <div class="text-sm text-green-400">Dog created!</div>
    {/if}
    <div class="flex gap-3 pt-2">
      <button type="submit" class="bg-blue-600 hover:bg-blue-500 disabled:opacity-50 disabled:cursor-not-allowed text-white text-sm font-medium px-4 py-2 rounded transition-colors" disabled={submitting}>{submitting ? 'Saving...' : 'Save Dog'}</button>
      <button type="button" on:click={reset} class="text-slate-400 hover:text-slate-200 text-sm">Reset</button>
    </div>
  </form>
</div>
