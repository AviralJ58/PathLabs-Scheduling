import { apiClient } from "@/lib/api-client";
import type { Booking, DashboardSummary, ScanType } from "@/types/booking";

export async function getDashboardSummary() {
  const response = await apiClient.get<DashboardSummary>("/dashboard-summary");
  return response.data;
}

export async function getQueue(scanType: ScanType) {
  const response = await apiClient.get<Booking[]>(`/queue/${scanType}`);
  return response.data;
}

export async function markBookingPaid(id: number) {
  const response = await apiClient.patch<Booking>(`/booking/${id}/mark-paid`);
  return response.data;
}

export async function markBookingCompleted(id: number) {
  const response = await apiClient.patch<Booking>(`/booking/${id}/mark-completed`);
  return response.data;
}
