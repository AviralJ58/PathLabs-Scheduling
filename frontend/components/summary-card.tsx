import type { LucideIcon } from "lucide-react";

import { Card, CardContent } from "@/components/ui/card";

type SummaryCardProps = {
  title: string;
  value: number;
  icon: LucideIcon;
  tone?: "teal" | "green" | "blue" | "amber";
};

const toneClasses = {
  teal: "bg-teal-50 text-teal-700",
  green: "bg-emerald-50 text-emerald-700",
  blue: "bg-sky-50 text-sky-700",
  amber: "bg-amber-50 text-amber-700",
};

export function SummaryCard({ title, value, icon: Icon, tone = "teal" }: SummaryCardProps) {
  return (
    <Card>
      <CardContent className="flex items-center justify-between p-5">
        <div>
          <p className="text-sm text-muted-foreground">{title}</p>
          <p className="mt-2 text-3xl font-semibold tracking-normal">{value}</p>
        </div>
        <div className={`flex size-11 items-center justify-center rounded-md ${toneClasses[tone]}`}>
          <Icon className="size-5" />
        </div>
      </CardContent>
    </Card>
  );
}
