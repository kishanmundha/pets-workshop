<script lang="ts">
    import { onMount } from "svelte";
    import NewDogForm from './NewDogForm.svelte';

    interface Dog {
        id: number;
        name: string;
        breed: string;
    }

    export let dogs: Dog[] = [];
    interface Breed { id: number; name: string }
    let breeds: Breed[] = [];
    let loading = true;
    let error: string | null = null;

    let selectedBreed: string = '';
    let availableOnly: boolean = false;
    let controller: AbortController | null = null;

    const fetchBreeds = async () => {
        try {
            const res = await fetch('/api/breeds');
            if (res.ok) {
                breeds = await res.json();
            }
        } catch (_) {
            // silently ignore
        }
    };

    const fetchDogs = async () => {
        if (controller) controller.abort();
        controller = new AbortController();
        loading = true;
        error = null;
        try {
            const params = new URLSearchParams();
            if (selectedBreed) params.set('breed_id', selectedBreed);
            if (availableOnly) params.set('available_only', '1');
            const qs = params.toString();
            const url = qs ? `/api/dogs?${qs}` : '/api/dogs';
            const response = await fetch(url, { signal: controller.signal });
            if(response.ok) {
                dogs = await response.json();
            } else if (response.status !== 499) {
                error = `Failed to fetch data: ${response.status} ${response.statusText}`;
            }
        } catch (err) {
            if ((err as any)?.name !== 'AbortError') {
                error = `Error: ${err instanceof Error ? err.message : String(err)}`;
            }
        } finally {
            loading = false;
        }
    };

    let showModal = false;

    const handleCreated = () => {
        showModal = false;
        fetchDogs();
    };

    // initial load
    onMount(() => {
        fetchBreeds();
        fetchDogs();
    });

    // Refetch will be triggered explicitly via on:change handlers on controls.
</script>

<div>
    <div class="flex items-center justify-between mb-6">
        <h2 class="text-2xl font-medium text-slate-100">Available Dogs</h2>
        <button on:click={() => showModal = true} class="px-4 py-2 rounded bg-blue-600 hover:bg-blue-500 text-sm font-medium text-white transition-colors shadow-md shadow-blue-900/30">Add Dog</button>
    </div>
    <div class="flex flex-col sm:flex-row gap-4 mb-6 items-start sm:items-end">
        <div class="flex flex-col">
            <label class="text-sm text-slate-400 mb-1" for="breedFilter">Breed</label>
            <select id="breedFilter" bind:value={selectedBreed} on:change={fetchDogs} class="bg-slate-800 border border-slate-700 text-slate-100 rounded px-3 py-2 focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500">
                <option value=''>All Breeds</option>
                {#each breeds as b}
                    <option value={b.id}>{b.name}</option>
                {/each}
            </select>
        </div>
        <label class="inline-flex items-center gap-2 cursor-pointer select-none text-slate-300 mt-2 sm:mt-0">
            <input type="checkbox" bind:checked={availableOnly} on:change={fetchDogs} class="h-4 w-4 rounded border-slate-600 bg-slate-800 text-blue-500 focus:ring-blue-500" />
            <span class="text-sm">Only show available</span>
        </label>
    </div>
    
    {#if loading}
        <!-- loading animation -->
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {#each Array(6) as _, i}
                <div class="bg-slate-800/60 backdrop-blur-sm rounded-xl overflow-hidden shadow-lg border border-slate-700/50">
                    <div class="p-6">
                        <div class="animate-pulse">
                            <div class="h-6 bg-slate-700 rounded w-3/4 mb-3"></div>
                            <div class="h-4 bg-slate-700 rounded w-1/2 mb-4"></div>
                            <div class="h-4 bg-slate-700 rounded w-1/4 mt-6"></div>
                        </div>
                    </div>
                </div>
            {/each}
        </div>
    {:else if error}
        <!-- error display -->
        <div class="text-center py-12 bg-slate-800/50 backdrop-blur-sm rounded-xl border border-slate-700">
            <p class="text-red-400">{error}</p>
        </div>
    {:else if dogs.length === 0}
        <!-- no dogs found -->
        <div class="text-center py-12 bg-slate-800/50 backdrop-blur-sm rounded-xl border border-slate-700">
            <p class="text-slate-300">No dogs available at the moment.</p>
        </div>
    {:else}
        <!-- dog list -->
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {#each dogs as dog (dog.id)}
                <a 
                    href={`/dog/${dog.id}`} 
                    class="group block bg-slate-800/60 backdrop-blur-sm rounded-xl overflow-hidden shadow-lg border border-slate-700/50 hover:border-blue-500/50 hover:shadow-blue-500/10 hover:shadow-xl transition-all duration-300 hover:translate-y-[-6px]"
                >
                    <div class="p-6 relative">
                        <div class="absolute inset-0 bg-gradient-to-r from-blue-600/10 to-purple-600/5 opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>
                        <div class="relative z-10">
                            <h3 class="text-xl font-semibold text-slate-100 mb-2 group-hover:text-blue-400 transition-colors">{dog.name}</h3>
                            <p class="text-slate-400 mb-4">{dog.breed}</p>
                            <div class="mt-4 text-sm text-blue-400 font-medium flex items-center">
                                <span>View details</span>
                                <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4 ml-1 transform transition-transform duration-300 group-hover:translate-x-2" viewBox="0 0 20 20" fill="currentColor">
                                    <path fill-rule="evenodd" d="M12.293 5.293a1 1 0 011.414 0l4 4a1 1 0 010 1.414l-4 4a1 1 0 01-1.414-1.414L14.586 11H3a1 1 0 110-2h11.586l-2.293-2.293a1 1 0 010-1.414z" clip-rule="evenodd" />
                                </svg>
                            </div>
                        </div>
                    </div>
                </a>
            {/each}
        </div>
    {/if}

    {#if showModal}
        <div class="fixed inset-0 z-40 flex items-start sm:items-center justify-center p-4">
            <div class="absolute inset-0 bg-slate-900/80 backdrop-blur-sm" on:click={() => showModal = false}></div>
            <div class="relative z-50 w-full max-w-xl animate-fade-in-up">
                <div class="flex justify-between items-center mb-2">
                    <h3 class="text-lg font-semibold text-slate-100">Add New Dog</h3>
                    <button class="text-slate-400 hover:text-slate-200" on:click={() => showModal = false} aria-label="Close dialog">✕</button>
                </div>
                <NewDogForm on:created={handleCreated} />
            </div>
        </div>
    {/if}
</div>