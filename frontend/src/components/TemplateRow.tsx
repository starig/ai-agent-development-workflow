import * as Menu from "@radix-ui/react-dropdown-menu";
import { Ellipsis, Eye, History, PencilLine, Trash2 } from "lucide-react";
import { Link } from "react-router";
import { Button } from "./ui/button";
import { CategoryIcon, StatusBadge } from "./Shared";
import { categories, languages, relativeDate, type Template } from "@/domain";

type RowProps = { template: Template; remove: () => void };
function Actions({ template, remove }: RowProps) {
  const editable = template.status === "DRAFT";
  return (
    <Menu.Root>
      <Menu.Trigger asChild>
        <Button
          aria-label={"Actions for " + template.name}
          variant="ghost"
          size="icon"
          className="text-slate-600 data-[state=open]:bg-slate-100 [&_svg]:size-[19px]"
        >
          <Ellipsis />
        </Button>
      </Menu.Trigger>
      <Menu.Portal>
        <Menu.Content
          align="end"
          sideOffset={4}
          className="panel z-20 min-w-48 p-1.5 shadow-lg"
        >
          <Menu.Item className="menu-action" asChild>
            <Link to={"/templates/" + template.id}>
              {editable ? (
                <>
                  <PencilLine />
                  Edit draft
                </>
              ) : (
                <>
                  <Eye />
                  View template
                </>
              )}
            </Link>
          </Menu.Item>
          <Menu.Item className="menu-action" asChild>
            <Link to={"/templates/" + template.id + "?view=activity"}>
              <History />
              Activity history
            </Link>
          </Menu.Item>
          {editable && (
            <>
              <Menu.Separator className="my-1 border-t" />
              <Menu.Item className="menu-action text-red-700" onSelect={remove}>
                <Trash2 />
                Delete draft
              </Menu.Item>
            </>
          )}
        </Menu.Content>
      </Menu.Portal>
    </Menu.Root>
  );
}
export function TemplateRow({ template, remove }: RowProps) {
  const {
    id: templateId,
    category,
    language,
    name,
    status,
    updated_at: updated,
  } = template;
  return (
    <tr className="transition-colors hover:bg-slate-50/80">
      <td>
        <div className="flex items-center gap-3">
          <CategoryIcon category={category} />
          <div className="min-w-0">
            <Link
              to={"/templates/" + templateId}
              title={name}
              className="block truncate text-sm font-medium tracking-[-.012em] text-[#152037] hover:text-primary hover:underline"
            >
              {name}
            </Link>
            <div className="mt-1 text-xs text-muted md:hidden">
              {categories[category]} · {languages[language] ?? language}
              <span className="max-[465px]:hidden">
                {" "}
                · {relativeDate(updated)}
              </span>
            </div>
          </div>
        </div>
      </td>
      <td className="hidden md:table-cell">{categories[category]}</td>
      <td className="hidden md:table-cell">
        {languages[language] ?? language}
      </td>
      <td>
        <StatusBadge status={status} />
      </td>
      <td className="hidden md:table-cell">
        <time dateTime={updated} title={new Date(updated).toLocaleString()}>
          {relativeDate(updated)}
        </time>
      </td>
      <td>
        <Actions template={template} remove={remove} />
      </td>
    </tr>
  );
}
