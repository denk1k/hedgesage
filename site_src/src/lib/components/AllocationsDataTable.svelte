<script lang="ts">
  import {
    createSvelteTable,
    FlexRender,
  } from "$lib/components/ui/data-table/index.js";
  import {
    type ColumnDef,
    type SortingState,
    getCoreRowModel,
    getSortedRowModel
  } from "@tanstack/table-core";
  import ArrowDown from "@lucide/svelte/icons/arrow-down";
  import ArrowUp from "@lucide/svelte/icons/arrow-up";
  import * as Table from "$lib/components/ui/table/index.js";
  import { Button } from "$lib/components/ui/button/index.js";
  import type { Holding } from "$lib/data";

  let { data }: { data: Holding[] } = $props();

  // Large funds report thousands of holdings, and drawing them all at once freezes the page.
  const STEP = 500;
  let shown = $state(100);
  let sorting = $state<SortingState>([]);

  const columns: ColumnDef<Holding>[] = [
    { accessorKey: "ticker", header: "Ticker" },
    { accessorKey: "nameOfIssuer", header: "Company Name" },
    {
      accessorKey: "value",
      header: "Value",
      cell: ({ row }) =>
        row.original.value.toLocaleString("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }),
    },
    { accessorKey: "shares", header: "Shares", cell: ({ row }) => row.original.shares.toLocaleString("en-US") },
    {
      accessorKey: "allocation_percent",
      header: "Allocation %",
      cell: ({ row }) => `${row.original.allocation_percent.toFixed(2)}%`,
    },
  ];

  const table = createSvelteTable({
    get data() {
      return data;
    },
    columns,
    state: {
      get sorting() {
        return sorting;
      },
    },
    onSortingChange: (change) => {
      sorting = change instanceof Function ? change(sorting) : change;
    },
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
  });

  const rows = $derived(table.getRowModel().rows);
</script>

<div class="rounded-md border">
  <Table.Root>
    <Table.Header>
      {#each table.getHeaderGroups() as headerGroup}
        <Table.Row>
          {#each headerGroup.headers as header}
            {@const sorted = header.column.getIsSorted()}
            <Table.Head aria-sort={sorted ? (sorted === "asc" ? "ascending" : "descending") : undefined}>
              <Button variant="ghost" class="-mx-2 px-2 has-[>svg]:px-2" onclick={header.column.getToggleSortingHandler()}>
                <FlexRender
                  content={header.column.columnDef.header}
                  context={header.getContext()}
                />
                {#if sorted === "asc"}<ArrowUp class="size-4" />{:else if sorted === "desc"}<ArrowDown class="size-4" />{/if}
              </Button>
            </Table.Head>
          {/each}
        </Table.Row>
      {/each}
    </Table.Header>
    <Table.Body>
      {#each rows.slice(0, shown) as row (row.id)}
        <Table.Row>
          {#each row.getVisibleCells() as cell}
            <Table.Cell>
              <FlexRender
                  content={cell.column.columnDef.cell}
                  context={cell.getContext()}
                />
            </Table.Cell>
          {/each}
        </Table.Row>
      {/each}
    </Table.Body>
  </Table.Root>
</div>
{#if rows.length > shown}
  <div class="mt-4 flex items-center gap-4">
    <Button variant="outline" onclick={() => (shown += STEP)}>Show {Math.min(STEP, rows.length - shown)} more</Button>
    <p class="text-sm text-muted-foreground">
      {shown.toLocaleString("en-US")} of {rows.length.toLocaleString("en-US")} holdings shown
    </p>
  </div>
{/if}
