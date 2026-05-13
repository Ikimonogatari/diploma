import { PatientForm } from "@/components/patients/PatientForm";

export default function NewPatientPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Шинэ өвчтөн бүртгэх</h1>
        <p className="text-sm text-slate-500 mt-1">Өвчтөний мэдээллийг бүртгэнэ үү</p>
      </div>
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6 max-w-xl">
        <PatientForm />
      </div>
    </div>
  );
}
