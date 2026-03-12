import { Badge } from "@/components/ui/badge";
import type { ReleaseStatus, ReleaseType } from "@/types/api";

const statusStyles: Record<ReleaseStatus, string> = {
  draft: "bg-slate-100 text-slate-700",
  pending_publish: "bg-amber-100 text-amber-800",
  published: "bg-green-100 text-green-800",
  failed: "bg-red-100 text-red-800",
};

const typeStyles: Record<ReleaseType, string> = {
  sprint: "bg-blue-100 text-blue-800",
  hot_fix: "bg-orange-100 text-orange-800",
};

export function StatusBadge({ status }: { status: ReleaseStatus }) {
  return (
    <Badge variant="outline" className={statusStyles[status]}>
      {status.replace("_", " ")}
    </Badge>
  );
}

export function TypeBadge({ type }: { type: ReleaseType }) {
  return (
    <Badge variant="outline" className={typeStyles[type]}>
      {type === "hot_fix" ? "Hot Fix" : "Sprint"}
    </Badge>
  );
}
