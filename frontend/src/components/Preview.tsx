import { useState } from "react";
import {
  BadgeCheck,
  CheckCheck,
  Eye,
  MessageSquareText,
  WandSparkles,
} from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import { Button } from "./ui/button";
import type { Template } from "@/domain";
import { renderMessage, variables } from "@/draft";
import { api } from "@/api/client";

const examples = new Map(
  Object.entries({
    customer_name: "Alex Morgan",
    first_name: "Alex",
    order_id: "#48291",
    delivery_date: "Friday, May 16",
    discount: "20",
    promo_code: "SUMMER20",
    code: "480126",
    tracking_id: "PK-87123",
    date: "May 16",
    time: "2:30 PM",
  }),
);

function Conversation({ message }: { message: string }) {
  return (
    <section className="panel overflow-hidden" aria-label="Message preview">
      <div className="flex items-center gap-3 border-b px-5 py-4">
        <div className="grid size-9 place-items-center rounded-full bg-blue-50 text-primary">
          <MessageSquareText size={18} />
        </div>
        <div>
          <div className="flex items-center gap-1 font-semibold">
            Your business{" "}
            <BadgeCheck className="fill-primary text-white" size={17} />
          </div>
          <p className="text-xs text-muted">Business account</p>
        </div>
      </div>
      <div className="conversation min-h-64 px-5 pt-5 pb-9">
        <div className="mx-auto mb-5 w-fit rounded-full bg-white px-3 py-1 text-xs text-muted shadow-xs">
          Today
        </div>
        <div className="relative mr-4 rounded-xl rounded-tl-none border border-slate-200/70 bg-white px-4 pt-3 pb-2 text-[14px] leading-relaxed text-slate-800 shadow-xs before:absolute before:top-0 before:-left-2 before:border-5 before:border-transparent before:border-t-white before:border-r-white">
          <div aria-live="polite" className="whitespace-pre-wrap wrap-anywhere">
            {message || (
              <span className="text-muted">Your message will appear here.</span>
            )}
          </div>
          <div className="mt-1 flex items-center justify-end gap-1 text-[11px] text-muted">
            10:24 AM <CheckCheck size={15} className="text-blue-500" />
          </div>
        </div>
      </div>
    </section>
  );
}

export function Preview({
  body,
  saved,
  reload,
}: {
  body: string;
  saved?: Template;
  reload: () => void;
}) {
  const [samples, setSamples] = useState(new Map<string, string>());
  const names = variables(body);
  const values = Object.fromEntries(
    names.map((name) => [name, samples.get(name) ?? ""]),
  );
  const complete = Object.values(values).every((value) => value.trim());
  const message = renderMessage(body, samples);
  const compareSaved = Boolean(saved && saved.body === body && complete);
  const preview = useQuery({
    queryKey: ["preview", saved?.id, saved?.version, values],
    queryFn: () => api.preview(saved!.id, values),
    enabled: compareSaved,
    gcTime: 0,
  });
  return (
    <div className="min-w-0 space-y-4">
      <h2 className="flex items-center gap-2">
        <Eye size={18} className="text-muted" />
        Live preview
      </h2>
      <Conversation message={message} />
      {compareSaved && preview.data && preview.data.rendered !== message && (
        <div
          role="alert"
          className="rounded-lg border border-amber-200 bg-amber-50 p-4 text-amber-950"
        >
          The saved preview differs from this editor. Reloading discards local
          changes.
          <Button
            type="button"
            variant="outline"
            size="sm"
            className="mt-2 block"
            onClick={reload}
          >
            Reload latest
          </Button>
        </div>
      )}
      {compareSaved && preview.error && (
        <p role="alert" className="text-red-700">
          Server preview unavailable. Showing local text.{" "}
          <button
            className="underline"
            type="button"
            onClick={() => preview.refetch()}
          >
            Retry
          </button>
        </p>
      )}
      {names.length > 0 && (
        <section className="panel p-5">
          <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
            <h2>Sample values</h2>
            <Button
              type="button"
              variant="link"
              size="sm"
              className="px-0"
              onClick={() =>
                setSamples(
                  new Map(
                    names.map((name) => [
                      name,
                      examples.get(name) ?? "Sample value",
                    ]),
                  ),
                )
              }
            >
              <WandSparkles />
              Fill examples
            </Button>
          </div>
          <div className="space-y-3">
            {names.map((name) => (
              <label
                key={name}
                className="block text-[13px] font-medium wrap-anywhere"
              >
                {name}
                <input
                  className="field mt-1.5"
                  value={samples.get(name) ?? ""}
                  placeholder={examples.get(name) ?? "Sample value"}
                  onChange={(event) =>
                    setSamples(new Map(samples).set(name, event.target.value))
                  }
                />
              </label>
            ))}
          </div>
          <p className="mt-4 text-xs leading-relaxed text-muted">
            {!complete ? "Fill each sample to preview all variables. " : ""}
            Samples are for preview only.
          </p>
        </section>
      )}
    </div>
  );
}
