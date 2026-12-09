import {
  type ColumnDef,
  createPaginatedRowModel,
  flexRender,
  type RowData,
  rowPaginationFeature,
  tableFeatures,
  useTable,
} from "@tanstack/react-table"
import {
  ChevronLeft,
  ChevronRight,
  ChevronsLeft,
  ChevronsRight,
} from "lucide-react"

import { Button } from "@/components/ui/button"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"

const dataTableFeatures = tableFeatures({
  rowPaginationFeature,
  paginatedRowModel: createPaginatedRowModel(),
})

export type DataTableFeatures = typeof dataTableFeatures

interface DataTableProps<TData extends RowData> {
  columns: ColumnDef<DataTableFeatures, TData>[]
  data: TData[]
  pagination?: {
    pageIndex: number
    pageSize: number
    totalCount: number
    onPageIndexChange: (pageIndex: number) => void
    onPageSizeChange: (pageSize: number) => void
  }
}

export function DataTable<TData extends RowData>({
  columns,
  data,
  pagination,
}: DataTableProps<TData>) {
  const table = useTable({
    features: dataTableFeatures,
    data,
    columns,
  })
  const rows = pagination
    ? table.getCoreRowModel().rows
    : table.getRowModel().rows
  const pageIndex = pagination?.pageIndex ?? table.state.pagination.pageIndex
  const pageSize = pagination?.pageSize ?? table.state.pagination.pageSize
  const totalCount = pagination?.totalCount ?? data.length
  const pageCount = pagination
    ? Math.ceil(totalCount / pageSize)
    : table.getPageCount()
  const canGoToPreviousPage = pagination
    ? pageIndex > 0
    : table.getCanPreviousPage()
  const canGoToNextPage = pagination
    ? pageIndex < pageCount - 1
    : table.getCanNextPage()

  return (
    <div className="flex flex-col gap-4">
      <Table>
        <TableHeader>
          {table.getHeaderGroups().map((headerGroup) => (
            <TableRow key={headerGroup.id} className="hover:bg-transparent">
              {headerGroup.headers.map((header) => {
                return (
                  <TableHead key={header.id}>
                    {header.isPlaceholder
                      ? null
                      : flexRender(
                          header.column.columnDef.header,
                          header.getContext(),
                        )}
                  </TableHead>
                )
              })}
            </TableRow>
          ))}
        </TableHeader>
        <TableBody>
          {rows.length ? (
            rows.map((row) => (
              <TableRow key={row.id}>
                {row.getAllCells().map((cell) => (
                  <TableCell key={cell.id}>
                    {flexRender(cell.column.columnDef.cell, cell.getContext())}
                  </TableCell>
                ))}
              </TableRow>
            ))
          ) : (
            <TableRow className="hover:bg-transparent">
              <TableCell
                colSpan={columns.length}
                className="h-32 text-center text-muted-foreground"
              >
                No results found.
              </TableCell>
            </TableRow>
          )}
        </TableBody>
      </Table>

      {pageCount > 1 && (
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 p-4 border-t bg-muted/20">
          <div className="flex flex-col sm:flex-row sm:items-center gap-4">
            <div className="text-sm text-muted-foreground">
              Showing{" "}
              {pageIndex * pageSize + 1}{" "}
              to{" "}
              {Math.min(
                (pageIndex + 1) * pageSize,
                totalCount,
              )}{" "}
              of{" "}
              <span className="font-medium text-foreground">{totalCount}</span>{" "}
              entries
            </div>
            <div className="flex items-center gap-x-2">
              <p className="text-sm text-muted-foreground">Rows per page</p>
              <Select
                value={`${pageSize}`}
                onValueChange={(value) => {
                  if (pagination) {
                    pagination.onPageSizeChange(Number(value))
                  } else {
                    table.setPageSize(Number(value))
                  }
                }}
              >
                <SelectTrigger className="h-8 w-[70px]">
                  <SelectValue placeholder={pageSize} />
                </SelectTrigger>
                <SelectContent side="top">
                  {[5, 10, 25, 50].map((pageSize) => (
                    <SelectItem key={pageSize} value={`${pageSize}`}>
                      {pageSize}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </div>

          <div className="flex items-center gap-x-6">
            <div className="flex items-center gap-x-1 text-sm text-muted-foreground">
              <span>Page</span>
              <span className="font-medium text-foreground">
                {pageIndex + 1}
              </span>
              <span>of</span>
              <span className="font-medium text-foreground">
                {pageCount}
              </span>
            </div>

            <div className="flex items-center gap-x-1">
              <Button
                variant="outline"
                size="sm"
                className="h-8 w-8 p-0"
                onClick={() => {
                  if (pagination) {
                    pagination.onPageIndexChange(0)
                  } else {
                    table.setPageIndex(0)
                  }
                }}
                disabled={!canGoToPreviousPage}
              >
                <span className="sr-only">Go to first page</span>
                <ChevronsLeft className="h-4 w-4" />
              </Button>
              <Button
                variant="outline"
                size="sm"
                className="h-8 w-8 p-0"
                onClick={() => {
                  if (pagination) {
                    pagination.onPageIndexChange(pageIndex - 1)
                  } else {
                    table.previousPage()
                  }
                }}
                disabled={!canGoToPreviousPage}
              >
                <span className="sr-only">Go to previous page</span>
                <ChevronLeft className="h-4 w-4" />
              </Button>
              <Button
                variant="outline"
                size="sm"
                className="h-8 w-8 p-0"
                onClick={() => {
                  if (pagination) {
                    pagination.onPageIndexChange(pageIndex + 1)
                  } else {
                    table.nextPage()
                  }
                }}
                disabled={!canGoToNextPage}
              >
                <span className="sr-only">Go to next page</span>
                <ChevronRight className="h-4 w-4" />
              </Button>
              <Button
                variant="outline"
                size="sm"
                className="h-8 w-8 p-0"
                onClick={() => {
                  if (pagination) {
                    pagination.onPageIndexChange(pageCount - 1)
                  } else {
                    table.setPageIndex(pageCount - 1)
                  }
                }}
                disabled={!canGoToNextPage}
              >
                <span className="sr-only">Go to last page</span>
                <ChevronsRight className="h-4 w-4" />
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
