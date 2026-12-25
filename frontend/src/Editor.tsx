import { useRef, useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Link,
  useBeforeUnload,
  useBlocker,
  useNavigate,
  useParams,
  useSearchParams,
} from "react-router";
import {
  Archive,
  ArrowLeft,
  Check,
  FileText,
  History,
  RotateCcw,
  Send,
  X,
} from "lucide-react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Confirm, Failure, StatusBadge, WriteError } from "@/components/Shared";
import { Activity } from "@/components/Activity";
import { DraftFields } from "@/components/DraftFields";
import { Preview } from "@/components/Preview";
import { api, type Action } from "@/api/client";
import type { Draft, Template } from "@/domain";
import { draftSchema } from "@/draft";

const actions = {
  submit: {
    label: "Submit for review",
    icon: Send,
    description:
      "Your draft will be saved and locked for review. Use the demo controls to approve or reject it.",
    success: "Submitted for review",
  },
  archive: {
    label: "Archive",
    icon: Archive,
    description:
      "This template will be archived permanently and cannot be revised.",
    success: "Template archived",
  },
  revise: {
    label: "Revise",
    icon: RotateCcw,
    description: "Return this template to draft to edit and resubmit it.",
    success: "Returned to draft",
  },
  "demo/approve": {
    label: "Demo approve",
    icon: Check,
    description:
      "Simulate provider approval. The approved template will stay read-only.",
    success: "Template approved",
  },
  "demo/reject": {
    label: "Demo reject",
    icon: X,
    description:
      "Simulate a provider rejection. You can revise the rejected template.",
    success: "Template rejected",
  },
} satisfies Record<Action, object>;

function initialValues(saved?: Template): Draft {
  if (!saved)
    return { name: "", category: "UTILITY", language: "en", body: "" };
  const { name, category, language, body } = saved;
  return { name, category, language, body };
}

type Write =
  { action?: "submit"; draft: Draft } | { action: Exclude<Action, "submit"> };
async function applyWrite(
  request: Write,
  saved: Template | undefined,
  dirty: boolean,
) {
  if (!("draft" in request))
    return { result: await api.change(saved!, request.action) };
  const draft = saved && !dirty ? saved : await api.save(request.draft, saved);
  if (!request.action) return { result: draft };
  try {
    return { result: await api.change(draft, "submit") };
  } catch (error) {
    // A failed second request must not strand a newly created draft on the create route.
    if (draft === saved) throw error;
    return {
      result: draft,
      warning: error instanceof Error ? error.message : "Submission failed.",
    };
  }
}

function Editor({
  initial,
  reload,
}: {
  initial?: Template;
  reload: () => void;
}) {
  const [saved, setSaved] = useState(initial);
  const [confirm, setConfirm] = useState<Write>();
  const form = useForm<Draft>({
    resolver: zodResolver(draftSchema),
    defaultValues: initialValues(saved),
    mode: "onChange",
  });
  const { isDirty } = form.formState;
  const [params, setParams] = useSearchParams();
  const navigate = useNavigate();
  const cache = useQueryClient();
  const leaving = useRef(false);
  const status = saved?.status ?? "DRAFT";
  const editable = status === "DRAFT";
  const showActivity = saved && params.get("view") === "activity";

  const write = useMutation({
    mutationFn: (request: Write) => applyWrite(request, saved, isDirty),
    onSuccess: ({ result, warning }, request) => {
      if (saved) cache.setQueryData(["template", result.id], result);
      void cache.invalidateQueries({ queryKey: ["templates"] });
      void cache.invalidateQueries({ queryKey: ["activity", result.id] });
      form.reset(initialValues(result));
      if (saved) setSaved(result);
      if (warning)
        toast.error("Draft saved. Check submission status before retrying.", {
          description: warning,
        });
      else
        toast.success(
          request.action ? actions[request.action].success : "Draft saved",
        );
      if (!saved) {
        leaving.current = true;
        void navigate("/templates/" + result.id, { replace: true });
      }
    },
  });
  const blocked = useBlocker(
    ({ currentLocation, nextLocation }) =>
      !leaving.current &&
      (isDirty || write.isPending) &&
      currentLocation.pathname !== nextLocation.pathname,
  );
  useBeforeUnload((event) => {
    if (isDirty || write.isPending) event.preventDefault();
  });
  function actionButton(action: Action, secondary = false) {
    const { icon: Icon, label } = actions[action];
    const disabled = write.isPending || (action === "archive" && isDirty);
    const request =
      action === "submit"
        ? form.handleSubmit((draft) => setConfirm({ action, draft }))
        : () => setConfirm({ action });
    return (
      <Button
        type="button"
        variant={secondary ? "outline" : "default"}
        onClick={request}
        disabled={disabled}
      >
        <Icon />
        {label}
      </Button>
    );
  }
  const body = form.watch("body");
  return (
    <>
      <Link
        to="/"
        className="mb-5 inline-flex items-center gap-2 text-[13px] font-medium text-muted hover:text-primary"
      >
        <ArrowLeft size={15} />
        Templates
      </Link>
      <header className="mb-7 flex flex-wrap items-center justify-between gap-5">
        <div className="flex min-w-0 flex-wrap items-center gap-3">
          <h1 className="wrap-anywhere">
            {saved ? saved.name : "Create template"}
          </h1>
          <StatusBadge status={status} />
        </div>
        {!showActivity && (
          <div className="flex flex-wrap gap-2">
            {saved &&
              ["DRAFT", "REJECTED", "APPROVED"].includes(status) &&
              actionButton("archive", true)}
            {editable && (
              <>
                <Button
                  type="submit"
                  form="draft-fields"
                  variant="outline"
                  disabled={write.isPending || Boolean(saved && !isDirty)}
                >
                  Save draft
                </Button>
                {actionButton("submit")}
              </>
            )}
            {status === "IN_REVIEW" && (
              <>
                {actionButton("demo/reject", true)}
                {actionButton("demo/approve")}
              </>
            )}
            {status === "REJECTED" && actionButton("revise")}
          </div>
        )}
      </header>
      {saved && (
        <div className="mb-6 flex gap-6 border-b">
          <button
            type="button"
            className="tab"
            aria-pressed={!showActivity}
            onClick={() => setParams({}, { replace: true })}
          >
            <FileText size={16} />
            Content
          </button>
          <button
            type="button"
            className="tab"
            aria-pressed={showActivity}
            onClick={() => setParams({ view: "activity" }, { replace: true })}
          >
            <History size={16} />
            Activity
          </button>
        </div>
      )}
      {write.error && <WriteError error={write.error} reload={reload} />}
      <div className="grid items-start gap-7 md:grid-cols-[minmax(0,1.3fr)_minmax(300px,1fr)] xl:gap-10">
        {showActivity ? (
          <Activity templateId={saved.id} />
        ) : (
          <form
            id="draft-fields"
            className="min-w-0"
            onSubmit={form.handleSubmit((draft) => {
              if (editable && !write.isPending) write.mutate({ draft });
            })}
          >
            <DraftFields
              form={form}
              body={body}
              disabled={!editable || write.isPending}
            />
          </form>
        )}
        <Preview body={body} saved={saved} reload={reload} />
      </div>
      {confirm?.action && (
        <Confirm
          title={actions[confirm.action].label + "?"}
          label={actions[confirm.action].label}
          description={actions[confirm.action].description}
          danger={
            confirm.action === "archive" || confirm.action === "demo/reject"
          }
          cancel={() => setConfirm(undefined)}
          confirm={() => {
            write.mutate(confirm);
            setConfirm(undefined);
          }}
        />
      )}
      {blocked.state === "blocked" && !write.isPending && (
        <Confirm
          title="Discard unsaved changes?"
          label="Discard changes"
          description="Your edits to this draft will be lost."
          danger
          cancel={blocked.reset}
          confirm={blocked.proceed}
        />
      )}
    </>
  );
}

function ExistingTemplate({ templateId }: { templateId: string }) {
  const [revision, setRevision] = useState(0);
  const { data, error, isPending, refetch } = useQuery({
    queryKey: ["template", templateId],
    queryFn: () => api.read(templateId),
    gcTime: 0,
    refetchOnReconnect: false,
  });
  if (isPending)
    return (
      <div
        role="status"
        aria-label="Loading template"
        className="h-80 animate-pulse rounded-xl bg-slate-100"
      />
    );
  if (error)
    return (
      <>
        <Link to="/" className="mb-4 inline-block text-primary">
          Back to templates
        </Link>
        <Failure error={error} retry={refetch} />
      </>
    );
  return (
    <Editor
      key={templateId + revision}
      initial={data}
      reload={async () => {
        const next = await refetch();
        if (next.data) setRevision((current) => current + 1);
      }}
    />
  );
}
export function EditorPage() {
  const { templateId } = useParams();
  return templateId ? (
    <ExistingTemplate templateId={templateId} />
  ) : (
    <Editor reload={() => window.location.reload()} />
  );
}
