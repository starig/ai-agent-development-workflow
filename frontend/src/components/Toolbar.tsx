import { useEffect, useRef } from "react";
import {
  ChevronDown,
  CircleDot,
  Layers3,
  Languages,
  Search,
  X,
  type LucideIcon,
} from "lucide-react";
import { categories, languages, statuses } from "@/domain";

interface FilterProps {
  label: string;
  icon: LucideIcon;
  options: Record<string, string>;
  value: string;
  select: (value: string) => void;
}
function Filter({ label, icon: Icon, options, value, select }: FilterProps) {
  return (
    <label className="relative inline-flex h-10 min-w-0 max-[375px]:gap-0.5 max-[375px]:text-xs max-[375px]:px-0.5 items-center justify-center gap-1.5 rounded-lg border border-[#d9e0ea] bg-white px-2 text-[13px] font-medium text-slate-700 shadow-xs hover:bg-slate-50 focus-within:ring-2 focus-within:ring-blue-500 sm:gap-2 sm:px-3">
      <Icon size={15} className="hidden text-muted sm:block" />
      <span className={value ? "truncate text-primary" : "truncate"}>
        {Object.hasOwn(options, value) ? options[value] : label}
      </span>
      <ChevronDown size={14} className="shrink-0 text-muted" />
      <select
        aria-label={label}
        value={value}
        className="absolute inset-0 w-full opacity-0"
        onChange={(event) => select(event.target.value)}
      >
        <option value="">
          All{" "}
          {label === "Status"
            ? "statuses"
            : label === "Category"
              ? "categories"
              : "languages"}
        </option>
        {Object.entries(options).map(([code, name]) => (
          <option key={code} value={code}>
            {name}
          </option>
        ))}
      </select>
    </label>
  );
}
type Props = {
  params: URLSearchParams;
  update: (entries: Record<string, string>) => void;
};
export function Toolbar({ params, update }: Props) {
  const search = useRef<HTMLInputElement>(null);
  useEffect(() => {
    function shortcut(event: KeyboardEvent) {
      if (
        event.key === "/" &&
        !event.ctrlKey &&
        !event.metaKey &&
        document.activeElement === document.body
      ) {
        event.preventDefault();
        search.current?.focus();
      }
    }
    window.addEventListener("keydown", shortcut);
    return () => window.removeEventListener("keydown", shortcut);
  }, []);
  const query = params.get("q") ?? "";
  return (
    <div className="mt-8 mb-5 flex flex-col gap-3 min-[925px]:flex-row min-[925px]:items-center min-[925px]:justify-between">
      <div className="relative w-full min-[925px]:max-w-88">
        <Search size={17} className="absolute top-3 left-3.5 text-muted" />
        <input
          ref={search}
          aria-label="Search templates"
          type="search"
          placeholder="Search templates..."
          value={query}
          className="field pr-10 pl-10 [&::-webkit-search-cancel-button]:hidden"
          maxLength={4096}
          onChange={(event) => update({ q: event.target.value })}
        />
        {query ? (
          <button
            className="absolute inset-y-0 right-3 text-muted"
            aria-label="Clear search"
            onClick={() => update({ q: "" })}
          >
            <X size={15} />
          </button>
        ) : (
          <kbd className="absolute top-2.5 right-3 hidden h-5 w-5 rounded border text-center font-sans text-xs leading-[18px] text-muted md:block">
            /
          </kbd>
        )}
      </div>
      <div className="grid grid-cols-3 gap-2 md:flex md:shrink-0 md:gap-2.5">
        <Filter
          label="Status"
          icon={CircleDot}
          options={statuses}
          value={params.get("status") ?? ""}
          select={(status) => update({ status })}
        />
        <Filter
          label="Category"
          icon={Layers3}
          options={categories}
          value={params.get("category") ?? ""}
          select={(category) => update({ category })}
        />
        <Filter
          label="Language"
          icon={Languages}
          options={languages}
          value={params.get("language") ?? ""}
          select={(language) => update({ language })}
        />
      </div>
    </div>
  );
}
