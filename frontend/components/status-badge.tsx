import { Badge } from "@/components/ui/badge";

type StatusBadgeProps = {
  isPaid?: boolean;
  isCompleted?: boolean;
};

export function StatusBadge({ isPaid, isCompleted }: StatusBadgeProps) {
  if (isCompleted) {
    return <Badge variant="completed">Completed</Badge>;
  }

  if (isPaid) {
    return <Badge variant="paid">Paid</Badge>;
  }

  return <Badge variant="pending">Pending</Badge>;
}
