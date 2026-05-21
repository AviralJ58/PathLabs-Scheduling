"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import {
  getDashboardSummary,
  getQueue,
  markBookingCompleted,
  markBookingPaid,
} from "@/services/booking-service";
import type { Booking, ScanType } from "@/types/booking";

export const scanTypes: ScanType[] = ["XRAY", "CTSCAN", "USG"];

export function useDashboardSummary() {
  return useQuery({
    queryKey: ["dashboard-summary"],
    queryFn: getDashboardSummary,
    refetchInterval: 10000,
  });
}

export function useQueue(scanType: ScanType) {
  return useQuery({
    queryKey: ["queue", scanType],
    queryFn: () => getQueue(scanType),
    refetchInterval: 10000,
  });
}

function updateBookingInCache(queryClient: ReturnType<typeof useQueryClient>, booking: Booking) {
  queryClient.setQueryData<Booking[]>(["queue", booking.scan_type], (old = []) =>
    old.map((item) => (item.id === booking.id ? booking : item)),
  );
  queryClient.invalidateQueries({ queryKey: ["dashboard-summary"] });
}

export function useMarkPaid() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: markBookingPaid,
    onSuccess: (booking) => updateBookingInCache(queryClient, booking),
  });
}

export function useMarkCompleted() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: markBookingCompleted,
    onSuccess: (booking) => updateBookingInCache(queryClient, booking),
  });
}
