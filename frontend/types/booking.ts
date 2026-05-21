export type ScanType = "XRAY" | "CTSCAN" | "USG";

export type Booking = {
  id: number;
  patient_name: string;
  scan_type: ScanType;
  token_number: number;
  spoken_token: string;
  reporting_time: string;
  spoken_reporting_time: string;
  is_paid: boolean;
  is_completed: boolean;
};

export type DashboardSummary = {
  total_bookings: number;
  paid_bookings: number;
  completed_bookings: number;
  pending_bookings: number;
};
