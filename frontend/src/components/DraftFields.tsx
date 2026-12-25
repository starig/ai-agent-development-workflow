import { variables } from "@/draft";
import { Braces } from "lucide-react";
import type { UseFormReturn } from "react-hook-form";
import { categories, languages, type Draft } from "@/domain";

export function DraftFields({
  form,
  body,
  disabled,
}: {
  form: UseFormReturn<Draft>;
  body: string;
  disabled: boolean;
}) {
  const {
    register,
    formState: { errors },
  } = form;
  const names = variables(body);
  const language = form.watch("language");
  const choices = Object.hasOwn(languages, language)
    ? languages
    : { ...languages, [language]: language };
  return (
    <fieldset
      disabled={disabled}
      className="panel min-w-0 space-y-5 p-5 sm:p-6"
    >
      <h2>Template details</h2>
      <label className="block font-medium">
        Template name
        <input
          autoComplete="off"
          {...register("name")}
          aria-invalid={Boolean(errors.name)}
          aria-describedby="name-note"
          placeholder="order_confirmation"
          className="field mt-2"
        />
        <span
          id="name-note"
          className="mt-1.5 block text-xs font-normal text-muted"
        >
          {errors.name ? (
            <span role="alert" className="text-red-700">
              {errors.name.message}
            </span>
          ) : (
            "Use lowercase letters, numbers and underscores."
          )}
        </span>
      </label>
      <div className="grid gap-4 sm:grid-cols-2">
        <label className="font-medium">
          Category
          <select className="field mt-2 pr-2" {...register("category")}>
            {Object.entries(categories).map(([value, label]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </label>
        <label className="font-medium">
          Language
          <select className="field mt-2 pr-2" {...register("language")}>
            {Object.entries(choices).map(([value, label]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </label>
      </div>
      <div className="border-t pt-5">
        <div className="mb-2 flex justify-between">
          <label className="font-medium" htmlFor="body">
            Message body
          </label>
          <span className="text-xs text-muted">
            {Array.from(body).length} / 4096
          </span>
        </div>
        <textarea
          id="body"
          aria-invalid={Boolean(errors.body)}
          aria-describedby="body-note"
          className="field min-h-48 resize-y py-3 leading-relaxed"
          {...register("body")}
          placeholder="Hello {{customer_name}}, your order {{order_id}} has been confirmed."
        />
        <p id="body-note" className="mt-1 text-xs leading-relaxed text-muted">
          {errors.body ? (
            <span role="alert" className="text-red-700">
              {errors.body.message}
            </span>
          ) : (
            "Wrap variables in double braces, like {{customer_name}}."
          )}
        </p>
      </div>
      {names.length > 0 && (
        <div>
          <div className="mb-3 flex items-center gap-2 text-[13px] font-medium">
            <Braces size={15} />
            Detected variables ({names.length})
          </div>
          <div className="flex flex-wrap gap-2">
            {names.map((name) => (
              <code
                className="rounded-md bg-blue-50 px-2 py-1 text-xs text-blue-800 wrap-anywhere"
                key={name}
              >
                {"{{" + name + "}}"}
              </code>
            ))}
          </div>
        </div>
      )}
    </fieldset>
  );
}
