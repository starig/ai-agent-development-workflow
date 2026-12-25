import { useQuery } from "@tanstack/react-query";
import {
  Archive,
  Check,
  CirclePlus,
  FilePenLine,
  RotateCcw,
  Send,
  X,
} from "lucide-react";
import { api } from "@/api/client";
import type { Activity as Event } from "@/domain";
import { Failure, StatusBadge } from "./Shared";

const events = {
  CREATED: ["Draft created", CirclePlus],
  UPDATED: ["Draft updated", FilePenLine],
  SUBMITTED: ["Submitted for review", Send],
  APPROVED: ["Template approved", Check],
  REJECTED: ["Template rejected", X],
  REVISED: ["Returned to draft", RotateCcw],
  ARCHIVED: ["Template archived", Archive],
} as const satisfies Record<Event["action"], readonly [string, typeof Check]>;

export function Activity({ templateId }: { templateId: string }) {
  const { data, error, isPending, refetch } = useQuery({
    queryKey: ["activity", templateId],
    queryFn: () => api.activity(templateId),
  });
  if (isPending)
    return (
      <div
        className="h-60 animate-pulse rounded-xl bg-slate-100"
        role="status"
        aria-label="Loading activity"
      />
    );
  if (error) return <Failure error={error} retry={refetch} />;
  return (
    <section className="panel px-6 py-5">
      <h2 className="mb-6">Activity history</h2>
      <ol aria-label="Activity history">
        {data.map((event) => {
          const [title, Icon] = events[event.action];
          return (
            <li
              key={event.id}
              className="relative flex items-start gap-3 pb-8 last:pb-1 not-last:before:absolute not-last:before:top-9 not-last:before:bottom-0 not-last:before:left-4.5 not-last:before:border-l"
            >
              <span className="grid size-9 shrink-0 place-items-center rounded-full bg-blue-50 text-primary">
                <Icon size={16} />
              </span>
              <div className="flex-1">
                <div className="mb-1.5 flex flex-wrap items-center gap-2.5 font-medium">
                  {title}
                  <StatusBadge status={event.status} />
                </div>
                <div className="text-[13px] text-muted">
                  <time dateTime={event.created_at}>
                    {new Date(event.created_at).toLocaleString("en", {
                      dateStyle: "medium",
                      timeStyle: "short",
                    })}
                  </time>{" "}
                  · Version {event.version}
                </div>
              </div>
            </li>
          );
        })}
      </ol>
    </section>
  );
}
