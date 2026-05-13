export type Role = "admin" | "doctor" | "patient";

export interface Profile {
  id: string;
  role: Role;
  full_name: string | null;
  phone: string | null;
  created_at: string;
}

export interface Patient {
  id: string;
  patient_code: string;
  full_name: string;
  dob: string | null;
  gender: string | null;
  phone: string | null;
  doctor_id: string;
  created_at: string;
}

export interface Diagnosis {
  id: string;
  patient_id: string;
  doctor_id: string;
  image_path: string | null;
  gradcam_path: string | null;
  predictions: Record<string, number> | null;
  top_labels: string[] | null;
  notes: string | null;
  created_at: string;
}

export interface PredictResponse {
  predictions: Record<string, number>;
  top_labels: string[];
  gradcam_b64: string;
}
