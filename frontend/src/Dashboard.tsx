import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  ArrowDown,
  ArrowUp,
  ArrowUpDown,
  ChevronLeft,
  ChevronRight,
  FileSearch,
  Plus,
} from "lucide-react";
import { Link, useSearchParams } from "react-router";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Confirm, Failure, WriteError } from "@/components/Shared";
import { Toolbar } from "@/components/Toolbar";
import { TemplateRow } from "@/components/TemplateRow";
import { api, type Filters } from "@/api/client";
import type { Template, Category, Status } from "@/domain";

function fromParams(params: URLSearchParams): Filters {
  return {
    q: params.get("q") || undefined,
    status: params.get("status") as Status | null,
    category: params.get("category") as Category | null,
    language: params.get("language"),
    page: Number(params.get("page")) || 1,
    page_size: 10,
    sort: params.get("sort") === "name" ? "name" : "updated_at",
    order: params.get("order") === "asc" ? "asc" : "desc",
  };
}
type Update = (entries: Record<string, string>) => void;
function Columns({ filters, update }: { filters: Filters; update: Update }) {
  function column(key: "name" | "updated_at", title: string) {
    const active = filters.sort === key;
    const Direction = !active
      ? ArrowUpDown
      : filters.order === "asc"
        ? ArrowUp
        : ArrowDown;
    return (
      <th
        className={key === "name" ? "" : "hidden w-[145px] md:table-cell"}
        aria-sort={
          active
            ? filters.order === "asc"
              ? "ascending"
              : "descending"
            : "none"
        }
      >
        <button
          className="inline-flex items-center gap-1.5 hover:text-primary"
          onClick={() =>
            update({
              sort: key,
              order: active && filters.order === "asc" ? "desc" : "asc",
            })
          }
        >
          {title}
          <Direction size={14} />
        </button>
      </th>
    );
  }
  return (
    <thead>
      <tr>
        {column("name", "Template name")}
        <th className="hidden w-[18%] md:table-cell">Category</th>
        <th className="hidden w-[14%] md:table-cell">Language</th>
        <th className="w-27 md:w-[16%]">Status</th>
        {column("updated_at", "Last updated")}
        <th className="w-10 md:w-16">
          <span className="sr-only">Actions</span>
        </th>
      </tr>
    </thead>
  );
}
function Pagination({
  page,
  total,
  size,
  update,
}: {
  page: number;
  total: number;
  size: number;
  update: Update;
}) {
  const last = Math.ceil(total / size);
  const start = Math.max(1, Math.min(page - 2, last - 4));
  return (
    <div className="flex flex-wrap items-center justify-between gap-3 pt-5 text-[13px] text-muted">
      <span>
        Showing{" "}
        <strong className="font-medium text-slate-800">
          {(page - 1) * size + 1}–{Math.min(page * size, total)}
        </strong>{" "}
        of <strong className="font-medium text-slate-800">{total}</strong>{" "}
        templates
      </span>
      <nav aria-label="Pagination" className="flex items-center gap-1">
        <Button
          aria-label="Previous page"
          size="icon"
          variant="outline"
          className="mr-1"
          disabled={page <= 1}
          onClick={() => update({ page: String(page - 1) })}
        >
          <ChevronLeft />
        </Button>
        {Array.from(
          { length: Math.min(5, last) },
          (_, index) => index + start,
        ).map((number) => (
          <Button
            key={number}
            variant="ghost"
            size="icon"
            className="text-[13px] aria-[current]:bg-blue-50 aria-[current]:text-primary"
            aria-current={number === page ? "page" : undefined}
            onClick={() => update({ page: String(number) })}
          >
            {number}
          </Button>
        ))}
        <Button
          aria-label="Next page"
          size="icon"
          variant="outline"
          className="ml-1"
          disabled={page >= last}
          onClick={() => update({ page: String(page + 1) })}
        >
          <ChevronRight />
        </Button>
      </nav>
    </div>
  );
}
export function Dashboard() {
  const [params, setParams] = useSearchParams();
  const [removing, setRemoving] = useState<Template>();
  const cache = useQueryClient();
  const filters = fromParams(params);
  const { data, error, isPending, refetch } = useQuery({
    queryKey: ["templates", filters],
    queryFn: () => api.list(filters),
  });
  function update(entries: Record<string, string>) {
    const next = new URLSearchParams(params);
    next.delete("page");
    for (const [key, value] of Object.entries(entries)) {
      if (value) next.set(key, value);
      else next.delete(key);
    }
    setParams(next, { replace: true });
  }
  const deletion = useMutation({
    mutationFn: api.remove,
    onSuccess: () => {
      toast.success("Draft deleted");
      if (data?.items.length === 1 && data.page > 1)
        update({ page: String(data.page - 1) });
      void cache.invalidateQueries({ queryKey: ["templates"] });
    },
  });
  return (
    <>
      <header className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <h1>Templates</h1>
          {data && (
            <span className="rounded-md border bg-slate-50 px-2 py-0.5 text-[13px] font-medium text-slate-600">
              {data.total}
            </span>
          )}
        </div>
        <Button
          asChild
          className="px-3 text-[13px] sm:px-4 sm:text-sm [&_svg]:size-[18px]"
        >
          <Link to="/templates/new">
            <Plus />
            Create template
          </Link>
        </Button>
      </header>
      <Toolbar params={params} update={update} />
      {deletion.error && (
        <WriteError
          error={deletion.error}
          reload={() => {
            deletion.reset();
            void refetch();
          }}
        />
      )}
      {error ? (
        <Failure error={error} retry={refetch} />
      ) : isPending ? (
        <div
          role="status"
          aria-label="Loading templates"
          className="panel space-y-6 p-5"
        >
          {Array.from({ length: 8 }, (_, index) => (
            <div
              className="h-8 animate-pulse rounded bg-slate-100"
              key={index}
            />
          ))}
        </div>
      ) : data.items.length === 0 ? (
        <div className="panel flex flex-col items-center gap-3 px-5 py-16 text-center">
          <FileSearch className="text-muted" />
          <h2>No templates found</h2>
          {params.size ? (
            <Button variant="outline" onClick={() => setParams({})}>
              Clear filters
            </Button>
          ) : (
            <p className="text-muted">Create a template to get started.</p>
          )}
        </div>
      ) : (
        <>
          <div className="panel overflow-hidden">
            <table aria-label="Templates" className="template-table">
              <Columns filters={filters} update={update} />
              <tbody>
                {data.items.map((template) => (
                  <TemplateRow
                    key={template.id}
                    template={template}
                    remove={() => setRemoving(template)}
                  />
                ))}
              </tbody>
            </table>
          </div>
          <Pagination
            page={data.page}
            size={data.page_size}
            total={data.total}
            update={update}
          />
        </>
      )}
      {removing && (
        <Confirm
          title="Delete draft?"
          description={
            "This permanently deletes " +
            removing.name +
            " and its activity history."
          }
          label="Delete draft"
          danger
          cancel={() => setRemoving(undefined)}
          confirm={() => {
            deletion.mutate(removing);
            setRemoving(undefined);
          }}
        />
      )}
    </>
  );
}
