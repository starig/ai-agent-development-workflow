import { useState } from "react";
import * as Dialog from "@radix-ui/react-dialog";
import {
  Archive,
  Blocks,
  Building2,
  CheckCircle2,
  Clock3,
  CircleX,
  FilePenLine,
  Menu,
  X,
} from "lucide-react";
import { Link, Outlet, useLocation, useSearchParams } from "react-router";
import { Toaster } from "sonner";
import { Button } from "@/components/ui/button";
import { CategoryIcon } from "./Shared";
import { categories, type Category } from "@/domain";

function Brand() {
  return (
    <Link
      to="/"
      className="flex w-fit items-center gap-2.5 text-[20px] font-bold tracking-[-.045em]"
    >
      <img alt="" width={32} height={32} src="/logo.svg" />
      MessageKit
    </Link>
  );
}

const links = [
  ["", "All templates", Blocks],
  ["DRAFT", "Drafts", FilePenLine],
  ["IN_REVIEW", "In review", Clock3],
  ["APPROVED", "Approved", CheckCircle2],
  ["REJECTED", "Rejected", CircleX],
  ["ARCHIVED", "Archived", Archive],
] as const;
function Navigation({ close }: { close?: () => void }) {
  const { pathname } = useLocation();
  const [params] = useSearchParams();
  const selected =
    pathname === "/"
      ? params.get("status") || params.get("category") || ""
      : null;
  return (
    <div className="flex min-h-full flex-col p-4">
      <div className="px-2.5 pt-3 pb-10" onClick={close}>
        <Brand />
      </div>
      <nav className="space-y-1" aria-label="Template views">
        <h2 className="nav-title">Workspace</h2>
        {links.map(([status, label, Icon]) => (
          <Link
            className="nav-link"
            key={label}
            to={status ? "/?status=" + status : "/"}
            aria-current={selected === status ? "page" : undefined}
            onClick={close}
          >
            <Icon size={17} />
            {label}
          </Link>
        ))}
        <h2 className="nav-title mt-7">Categories</h2>
        {Object.entries(categories).map(([category, label]) => (
          <Link
            key={category}
            className="nav-link"
            to={"/?category=" + category}
            aria-current={selected === category ? "page" : undefined}
            onClick={close}
          >
            <CategoryIcon small category={category as Category} />
            {label}
          </Link>
        ))}
      </nav>
      <div className="mt-auto pt-10">
        <div className="flex items-center gap-3 border-t px-2 py-2 pt-5">
          <span className="grid size-9 place-items-center rounded-lg border bg-white text-slate-600">
            <Building2 size={18} />
          </span>
          <div>
            <div className="text-[13px] font-semibold">Local workspace</div>
            <div className="text-xs text-muted">Demo environment</div>
          </div>
        </div>
      </div>
    </div>
  );
}

export function Shell() {
  const [open, setOpen] = useState(false);
  return (
    <>
      <a
        className="sr-only focus:not-sr-only focus:fixed focus:z-50 focus:bg-white focus:p-3"
        href="#main"
      >
        Skip to content
      </a>
      <aside className="fixed inset-y-0 left-0 hidden w-56 overflow-y-auto border-r bg-sidebar lg:block xl:w-60">
        <Navigation />
      </aside>
      <div className="flex items-center justify-between border-b px-5 py-3 lg:hidden">
        <Brand />
        <Dialog.Root open={open} onOpenChange={setOpen}>
          <Dialog.Trigger asChild>
            <Button size="icon" variant="ghost" aria-label="Open navigation">
              <Menu />
            </Button>
          </Dialog.Trigger>
          <Dialog.Portal>
            <Dialog.Overlay className="fixed inset-0 z-30 bg-slate-900/25" />
            <Dialog.Content
              className="fixed inset-y-0 left-0 z-40 w-68 overflow-y-auto bg-sidebar"
              aria-describedby={undefined}
            >
              <Dialog.Title className="sr-only">Navigation</Dialog.Title>
              <Dialog.Close asChild>
                <Button
                  className="absolute top-7 right-4"
                  size="icon"
                  variant="ghost"
                  aria-label="Close navigation"
                >
                  <X />
                </Button>
              </Dialog.Close>
              <Navigation close={() => setOpen(false)} />
            </Dialog.Content>
          </Dialog.Portal>
        </Dialog.Root>
      </div>
      <main id="main" className="lg:ml-56 xl:ml-60">
        <div className="mx-auto max-w-360 px-5 py-6 sm:px-8 sm:py-9 xl:px-12 xl:py-11">
          <Outlet />
        </div>
      </main>
      <Toaster position="bottom-right" richColors />
    </>
  );
}
