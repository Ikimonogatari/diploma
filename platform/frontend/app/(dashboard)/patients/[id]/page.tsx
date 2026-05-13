import Link from "next/link";
import { notFound } from "next/navigation";
import { createClient } from "@/lib/supabase/server";
import { Plus, User, Phone, Calendar, Stethoscope, ChevronRight, ArrowLeft } from "lucide-react";
import { LABEL_NAMES } from "@/lib/constants";

export default async function PatientDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const supabase = await createClient();
  const { data: patient } = await supabase
    .from("patients")
    .select("*")
    .eq("id", id)
    .single();
  if (!patient) notFound();

  const { data: diagnoses } = await supabase
    .from("diagnoses")
    .select("id, top_labels, notes, created_at")
    .eq("patient_id", id)
    .order("created_at", { ascending: false });

  const genderLabel =
    patient.gender === "male"
      ? "Эрэгтэй"
      : patient.gender === "female"
        ? "Эмэгтэй"
        : "—";

  return (
    <div className="space-y-6">
      {/* Back + Header */}
      <div>
        <Link href="/patients" className="inline-flex items-center gap-1.5 text-sm text-slate-400 hover:text-slate-600 transition-colors mb-4">
          <ArrowLeft className="w-3.5 h-3.5" />
          Өвчтөнүүд
        </Link>
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 rounded-xl bg-sky-50 flex items-center justify-center">
              <User className="w-6 h-6 text-sky-500" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-slate-900">{patient.full_name}</h1>
              <p className="text-sm text-slate-500 mt-0.5">{patient.patient_code}</p>
            </div>
          </div>
          <Link
            href={`/diagnose?patientId=${id}`}
            className="flex items-center gap-2 px-4 py-2.5 text-sm font-semibold text-white bg-sky-600 rounded-lg hover:bg-sky-700 transition-colors shadow-sm"
          >
            <Plus className="w-4 h-4" />
            Оношилгоо хийх
          </Link>
        </div>
      </div>

      {/* Patient info */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-5">
        <h2 className="text-sm font-semibold text-slate-900 mb-4">Өвчтөний мэдээлэл</h2>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-slate-50 flex items-center justify-center shrink-0">
              <User className="w-4 h-4 text-slate-400" />
            </div>
            <div>
              <p className="text-xs text-slate-400">Хүйс</p>
              <p className="text-sm font-medium text-slate-800">{genderLabel}</p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-slate-50 flex items-center justify-center shrink-0">
              <Phone className="w-4 h-4 text-slate-400" />
            </div>
            <div>
              <p className="text-xs text-slate-400">Утас</p>
              <p className="text-sm font-medium text-slate-800">{patient.phone ?? "—"}</p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-slate-50 flex items-center justify-center shrink-0">
              <Calendar className="w-4 h-4 text-slate-400" />
            </div>
            <div>
              <p className="text-xs text-slate-400">Төрсөн огноо</p>
              <p className="text-sm font-medium text-slate-800">{patient.dob ?? "—"}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Diagnosis history */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-100 flex items-center justify-between">
          <h2 className="text-sm font-semibold text-slate-900">
            Оношилгооны түүх
          </h2>
          <span className="text-xs text-slate-400">{diagnoses?.length ?? 0} удаа</span>
        </div>
        {diagnoses && diagnoses.length > 0 ? (
          <div className="divide-y divide-slate-50">
            {diagnoses.map((d) => (
              <Link
                key={d.id}
                href={`/diagnose/${d.id}`}
                className="flex items-center justify-between px-5 py-4 hover:bg-slate-50 transition-colors group"
              >
                <div className="flex items-start gap-3">
                  <div className="w-8 h-8 rounded-lg bg-teal-50 flex items-center justify-center shrink-0 mt-0.5">
                    <Stethoscope className="w-3.5 h-3.5 text-teal-500" />
                  </div>
                  <div>
                    <p className="text-xs text-slate-400 mb-1.5">
                      {new Date(d.created_at).toLocaleString("mn-MN")}
                    </p>
                    {Array.isArray(d.top_labels) && d.top_labels.length > 0 ? (
                      <div className="flex flex-wrap gap-1">
                        {d.top_labels.map((label: string) => (
                          <span
                            key={label}
                            className="inline-flex px-2 py-0.5 text-xs font-medium bg-sky-50 text-sky-700 border border-sky-100 rounded-full"
                          >
                            {LABEL_NAMES[label] ?? label}
                          </span>
                        ))}
                      </div>
                    ) : (
                      <span className="text-xs text-slate-400">Шошго байхгүй</span>
                    )}
                  </div>
                </div>
                <ChevronRight className="w-4 h-4 text-slate-300 group-hover:text-slate-500 transition-colors shrink-0" />
              </Link>
            ))}
          </div>
        ) : (
          <div className="py-12 text-center">
            <Stethoscope className="w-8 h-8 text-slate-200 mx-auto mb-2" />
            <p className="text-sm text-slate-400">Оношилгоо байхгүй</p>
          </div>
        )}
      </div>
    </div>
  );
}
