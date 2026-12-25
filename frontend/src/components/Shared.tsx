import * as AlertDialog from "@radix-ui/react-alert-dialog";
import {
  AlertTriangle,
  ArrowRight,
  Megaphone,
  ShieldCheck,
  Package,
  RefreshCw,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { statuses, type Category, type Status } from "@/domain";
import { ApiError } from "@/api/client";

const tones: Record<Status, string> = {
  DRAFT: "bg-slate-100 text-slate-600 before:bg-slate-400",
  IN_REVIEW: "bg-amber-50 text-amber-800 before:bg-amber-500",
  APPROVED: "bg-emerald-50 text-emerald-800 before:bg-emerald-500",
  REJECTED: "bg-red-50 text-red-700 before:bg-red-500",
  ARCHIVED: "bg-zinc-100 text-zinc-600 before:bg-zinc-500",
};
export function StatusBadge({ status }: { status: Status }) {
  return (
    <span
      className={
        "inline-flex w-fit items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-medium whitespace-nowrap before:size-1.5 before:rounded-full " +
        tones[status]
      }
    >
      {statuses[status]}
    </span>
  );
}

export function CategoryIcon({
  category,
  small = false,
}: {
  category: Category;
  small?: boolean;
}) {
  const icons = {
    UTILITY: [Package, "bg-blue-50 text-blue-600"],
    MARKETING: [Megaphone, "bg-violet-50 text-violet-600"],
    AUTHENTICATION: [ShieldCheck, "bg-teal-50 text-teal-700"],
  } as const satisfies Record<Category, readonly [typeof Package, string]>;
  const [Icon, colors] = icons[category];
  return (
    <span
      className={
        "inline-grid shrink-0 place-items-center rounded-lg " +
        (small ? "size-[18px]" : "size-8 " + colors)
      }
    >
      <Icon size={small ? 17 : 16} />
    </span>
  );
}
export function Failure({ error, retry }: { error: Error; retry: () => void }) {
  return (
    <div
      role="alert"
      className="panel flex flex-col items-center gap-3 px-6 py-14 text-center"
    >
      <AlertTriangle className="text-amber-600" />
      <h2>Couldn’t load this view</h2>
      <p className="text-muted">{error.message}</p>
      <Button type="button" variant="outline" onClick={retry}>
        <RefreshCw />
        Retry
      </Button>
    </div>
  );
}
export function WriteError({
  error,
  reload,
}: {
  error: Error;
  reload: () => void;
}) {
  const conflict =
    error instanceof ApiError &&
    ["invalid_transition", "version_conflict", "not_found"].includes(
      error.code,
    );
  return (
    <div
      role="alert"
      className="mb-5 flex flex-wrap items-center gap-3 rounded-lg border border-red-200 bg-red-50 p-4 text-red-900"
    >
      <AlertTriangle size={17} />
      {conflict
        ? "The saved template changed. Reloading discards local changes."
        : error.message}
      {conflict && (
        <Button type="button" variant="outline" size="sm" onClick={reload}>
          Reload latest
          <ArrowRight />
        </Button>
      )}
    </div>
  );
}
type ConfirmProps = {
  title: string;
  description: string;
  label: string;
  danger?: boolean;
  cancel: () => void;
  confirm: () => void;
};
export function Confirm({
  title,
  description,
  label,
  danger,
  cancel,
  confirm,
}: ConfirmProps) {
  return (
    <AlertDialog.Root
      open
      onOpenChange={(open) => {
        if (!open) cancel();
      }}
    >
      <AlertDialog.Portal>
        <AlertDialog.Overlay className="fixed inset-0 z-40 bg-slate-950/35" />
        <AlertDialog.Content className="panel fixed top-1/2 left-1/2 z-50 w-[min(430px,92vw)] -translate-1/2 p-6 shadow-lg">
          <AlertDialog.Title className="text-lg font-semibold">
            {title}
          </AlertDialog.Title>
          <AlertDialog.Description className="mt-2 mb-6 wrap-anywhere leading-relaxed text-muted">
            {description}
          </AlertDialog.Description>
          <div className="flex flex-wrap justify-end gap-2">
            <AlertDialog.Cancel asChild>
              <Button variant="outline">Cancel</Button>
            </AlertDialog.Cancel>
            <Button
              variant={danger ? "destructive" : "default"}
              onClick={confirm}
            >
              {label}
            </Button>
          </div>
        </AlertDialog.Content>
      </AlertDialog.Portal>
    </AlertDialog.Root>
  );
}
