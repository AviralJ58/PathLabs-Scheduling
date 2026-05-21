"use client";

import { CheckCircle2, CreditCard, Loader2 } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { StatusBadge } from "@/components/status-badge";
import { useMarkCompleted, useMarkPaid, useQueue } from "@/hooks/use-bookings";
import type { Booking, ScanType } from "@/types/booking";

type QueueTableProps = {
  scanType: ScanType;
};

function formatReportingTime(value: string) {
  return new Intl.DateTimeFormat("en-IN", {
    hour: "numeric",
    minute: "2-digit",
    hour12: true,
    day: "2-digit",
    month: "short",
  }).format(new Date(value));
}

function QueueSkeleton() {
  return (
    <div className="space-y-3">
      {[1, 2, 3].map((item) => (
        <div className="grid grid-cols-1 gap-3 rounded-md border border-border p-3 md:grid-cols-6" key={item}>
          <Skeleton className="h-5 w-16" />
          <Skeleton className="h-5 w-36" />
          <Skeleton className="h-5 w-28" />
          <Skeleton className="h-5 w-20" />
          <Skeleton className="h-8 w-24" />
          <Skeleton className="h-8 w-28" />
        </div>
      ))}
    </div>
  );
}

function BookingRow({ booking }: { booking: Booking }) {
  const markPaid = useMarkPaid();
  const markCompleted = useMarkCompleted();
  const isUpdatingPaid = markPaid.isPending && markPaid.variables === booking.id;
  const isUpdatingCompleted = markCompleted.isPending && markCompleted.variables === booking.id;

  return (
    <tr className="border-t border-border">
      <td className="whitespace-nowrap px-4 py-3 font-semibold text-foreground">#{booking.token_number}</td>
      <td className="px-4 py-3">
        <div className="font-medium">{booking.patient_name}</div>
        <div className="text-xs text-muted-foreground">{booking.spoken_token}</div>
      </td>
      <td className="whitespace-nowrap px-4 py-3 text-sm">{formatReportingTime(booking.reporting_time)}</td>
      <td className="px-4 py-3">
        <StatusBadge isPaid={booking.is_paid} isCompleted={booking.is_completed} />
      </td>
      <td className="px-4 py-3">
        <div className="flex flex-wrap gap-2">
          <Button
            disabled={booking.is_paid || isUpdatingPaid}
            onClick={() => markPaid.mutate(booking.id)}
            size="sm"
            variant="outline"
          >
            {isUpdatingPaid ? <Loader2 className="mr-1 size-3 animate-spin" /> : <CreditCard className="mr-1 size-3" />}
            Paid
          </Button>
          <Button
            disabled={booking.is_completed || isUpdatingCompleted}
            onClick={() => markCompleted.mutate(booking.id)}
            size="sm"
            variant="default"
          >
            {isUpdatingCompleted ? (
              <Loader2 className="mr-1 size-3 animate-spin" />
            ) : (
              <CheckCircle2 className="mr-1 size-3" />
            )}
            Complete
          </Button>
        </div>
      </td>
    </tr>
  );
}

export function QueueTable({ scanType }: QueueTableProps) {
  const queue = useQueue(scanType);

  return (
    <Card>
      <CardHeader className="flex-row items-start justify-between gap-3">
        <div>
          <CardTitle>{scanType}</CardTitle>
          <CardDescription>Auto-refreshes every 10 seconds</CardDescription>
        </div>
        <div className="rounded-md bg-muted px-2.5 py-1 text-sm font-medium text-muted-foreground">
          {queue.data?.length ?? 0} waiting
        </div>
      </CardHeader>
      <CardContent>
        {queue.isLoading ? (
          <QueueSkeleton />
        ) : queue.isError ? (
          <div className="rounded-md border border-red-200 bg-red-50 p-4 text-sm text-red-700">
            Could not load {scanType} queue.
          </div>
        ) : queue.data?.length ? (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[720px] text-left text-sm">
              <thead className="text-xs uppercase text-muted-foreground">
                <tr>
                  <th className="px-4 py-2 font-medium">Token</th>
                  <th className="px-4 py-2 font-medium">Patient</th>
                  <th className="px-4 py-2 font-medium">Reporting</th>
                  <th className="px-4 py-2 font-medium">Status</th>
                  <th className="px-4 py-2 font-medium">Actions</th>
                </tr>
              </thead>
              <tbody>
                {queue.data.map((booking) => (
                  <BookingRow booking={booking} key={booking.id} />
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="rounded-md border border-dashed border-border p-8 text-center text-sm text-muted-foreground">
            No bookings yet
          </div>
        )}
      </CardContent>
    </Card>
  );
}
