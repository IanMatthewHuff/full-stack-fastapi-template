import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute } from "@tanstack/react-router"
import { Search } from "lucide-react"
import { Suspense, useState } from "react"

import { ItemsService } from "@/client"
import { DataTable } from "@/components/Common/DataTable"
import AddItem from "@/components/Items/AddItem"
import { columns } from "@/components/Items/columns"
import PendingItems from "@/components/Pending/PendingItems"

function getItemsQueryOptions(pageIndex: number, pageSize: number) {
  return {
    queryFn: async () =>
      (
        await ItemsService.readItems({
          query: { skip: pageIndex * pageSize, limit: pageSize },
        })
      ).data,
    queryKey: ["items", pageIndex, pageSize],
  }
}

export const Route = createFileRoute("/_layout/items")({
  component: Items,
  head: () => ({
    meta: [
      {
        title: "Items - FastAPI Template",
      },
    ],
  }),
})

function ItemsTableContent() {
  const [pagination, setPagination] = useState({ pageIndex: 0, pageSize: 10 })
  const { data: items } = useSuspenseQuery(
    getItemsQueryOptions(pagination.pageIndex, pagination.pageSize),
  )

  if (items.count === 0) {
    return (
      <div className="flex flex-col items-center justify-center text-center py-12">
        <div className="rounded-full bg-muted p-4 mb-4">
          <Search className="h-8 w-8 text-muted-foreground" />
        </div>
        <h3 className="text-lg font-semibold">You don't have any items yet</h3>
        <p className="text-muted-foreground">Add a new item to get started</p>
      </div>
    )
  }

  return (
    <DataTable
      columns={columns}
      data={items.data}
      pagination={{
        ...pagination,
        totalCount: items.count,
        onPageIndexChange: (pageIndex) =>
          setPagination((current) => ({ ...current, pageIndex })),
        onPageSizeChange: (pageSize) =>
          setPagination({ pageIndex: 0, pageSize }),
      }}
    />
  )
}

function ItemsTable() {
  return (
    <Suspense fallback={<PendingItems />}>
      <ItemsTableContent />
    </Suspense>
  )
}

function Items() {
  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Items</h1>
          <p className="text-muted-foreground">Create and manage your items</p>
        </div>
        <AddItem />
      </div>
      <ItemsTable />
    </div>
  )
}
