"use client";

import { Activity, CheckCircle2, Clock3, CreditCard, RefreshCw } from "lucide-react";

import { QueueTable } from "@/components/queue-table";
import { SummaryCard } from "@/components/summary-card";
import { Skeleton } from "@/components/ui/skeleton";
import { scanTypes, useDashboardSummary } from "@/hooks/use-bookings";

function SummaryGrid() {
  const summary = useDashboardSummary();

  if (summary.isLoading) {
    return (
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {[1, 2, 3, 4].map((item) => (
          <Skeleton className="h-28" key={item} />
        ))}
      </div>
    );
  }

  if (summary.isError) {
    return (
      <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
        Could not load dashboard summary. Check that the FastAPI backend is running.
      </div>
    );
  }

  const data = summary.data ?? {
    total_bookings: 0,
    paid_bookings: 0,
    completed_bookings: 0,
    pending_bookings: 0,
  };

  return (
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
      <SummaryCard icon={Activity} title="Total bookings" tone="teal" value={data.total_bookings} />
      <SummaryCard icon={CreditCard} title="Paid bookings" tone="green" value={data.paid_bookings} />
      <SummaryCard icon={CheckCircle2} title="Completed" tone="blue" value={data.completed_bookings} />
      <SummaryCard icon={Clock3} title="Pending" tone="amber" value={data.pending_bookings} />
    </div>
  );
}

export default function DashboardPage() {
  return (
    <main className="min-h-screen">
      <header className="sticky top-0 z-10 border-b border-border bg-background/90 backdrop-blur">
        <div className="mx-auto flex max-w-7xl flex-col gap-4 px-4 py-4 sm:px-6 lg:flex-row lg:items-center lg:justify-between lg:px-8">
          <div>
            <div className="flex items-center gap-3">
              <div className="flex size-10 items-center justify-center rounded-md bg-primary text-primary-foreground">
                <Activity className="size-5" />
              </div>
              <div>
                <h1 className="text-xl font-semibold tracking-normal">PathLabs Scheduling</h1>
                <p className="text-sm text-muted-foreground">Voice AI scan queue dashboard</p>
              </div>
            </div>
          </div>
          <div className="flex items-center gap-2 rounded-md border border-border bg-white px-3 py-2 text-sm text-muted-foreground">
            <RefreshCw className="size-4" />
            Polling every 10 seconds
          </div>
        </div>
      </header>

      <div className="mx-auto max-w-7xl space-y-6 px-4 py-6 sm:px-6 lg:px-8">
        <SummaryGrid />

        <section className="grid gap-5">
          {scanTypes.map((scanType) => (
            <QueueTable key={scanType} scanType={scanType} />
          ))}
        </section>
      </div>
    </main>
  );
}
